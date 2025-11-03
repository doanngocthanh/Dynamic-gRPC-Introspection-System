# dispatcher.py
import grpc
import json
import base64
import sys
import os

# Add generated to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generated'))

from google.protobuf.json_format import MessageToDict, ParseDict
from google.protobuf.struct_pb2 import Struct
from google.protobuf.timestamp_pb2 import Timestamp
from datetime import datetime
import time
import uuid

import generic_data_pb2
import generic_data_pb2_grpc
from service_registry import SERVICE_CLASSES

class DispatcherServicer(generic_data_pb2_grpc.DispatcherServiceServicer):
    """
    Enhanced Dispatcher với hỗ trợ đầy đủ data types
    """
    
    def __init__(self):
        # Khởi tạo instance của tất cả service (singleton pattern)
        self.service_instances = {
            name: cls() for name, cls in SERVICE_CLASSES.items()
        }
    
    def Dispatch(self, request: generic_data_pb2.GenericRequest, context):
        """
        Main dispatch logic với hỗ trợ JSON, Binary, Text data
        """
        start_time = time.time()
        request_id = str(uuid.uuid4())
        
        service_name = request.service_name
        method_name = request.method_name
        
        # Extract metadata
        metadata = self._extract_metadata(request.metadata)
        
        # Convert payload dựa theo type
        payload = self._extract_payload(request)
        
        try:
            # 1. Tìm service instance
            if service_name not in self.service_instances:
                return self._error_response(
                    f"Service '{service_name}' not found",
                    "NOT_FOUND",
                    request_id,
                    start_time
                )
            
            service_instance = self.service_instances[service_name]
            
            # 2. Tìm method bằng reflection
            if not hasattr(service_instance, method_name):
                return self._error_response(
                    f"Method '{method_name}' not found in service '{service_name}'",
                    "NOT_FOUND",
                    request_id,
                    start_time
                )
            
            method = getattr(service_instance, method_name)
            
            # 3. Gọi method với payload
            result = method(payload)
            
            # 4. Build response dựa theo result type
            return self._build_response(result, request_id, start_time)
            
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"Error in Dispatch: {error_details}")
            return self._error_response(
                str(e),
                "INTERNAL_ERROR",
                request_id,
                start_time
            )
    
    def _extract_metadata(self, metadata_msg):
        """Extract request metadata"""
        if not metadata_msg or not metadata_msg.request_id:
            return {}
        
        return {
            "request_id": metadata_msg.request_id,
            "client_id": metadata_msg.client_id,
            "trace_id": metadata_msg.trace_id,
            "headers": dict(metadata_msg.headers),
            "timeout_ms": metadata_msg.timeout_ms
        }
    
    def _extract_payload(self, request):
        """
        Extract payload từ GenericRequest
        Hỗ trợ: JSON, Binary, Text, Multi-part
        """
        payload_type = request.WhichOneof("payload")
        
        if payload_type == "json_data":
            # Convert Protobuf Struct → Python dict
            return MessageToDict(request.json_data)
        
        elif payload_type == "binary_data":
            # Binary data (file, image, etc.)
            return {
                "binary": base64.b64encode(request.binary_data).decode('utf-8'),
                "type": "binary"
            }
        
        elif payload_type == "text_data":
            # Plain text data
            return {
                "text": request.text_data,
                "type": "text"
            }
        
        elif request.parts:
            # Multi-part data
            parts = {}
            for part in request.parts:
                part_data = self._extract_data_part(part)
                parts[part.name] = part_data
            return parts
        
        else:
            return {}
    
    def _extract_data_part(self, part):
        """Extract data từ DataPart message"""
        data_type = part.WhichOneof("data")
        
        result = {
            "content_type": part.content_type,
            "metadata": dict(part.metadata)
        }
        
        if data_type == "binary":
            result["binary"] = base64.b64encode(part.binary).decode('utf-8')
            result["type"] = "binary"
        elif data_type == "json":
            result["json"] = MessageToDict(part.json)
            result["type"] = "json"
        elif data_type == "text":
            result["text"] = part.text
            result["type"] = "text"
        
        return result
    
    def _build_response(self, result, request_id, start_time):
        """
        Build GenericResponse từ result
        Tự động detect response type
        """
        processing_time = int((time.time() - start_time) * 1000)
        
        # Build response metadata
        response_metadata = generic_data_pb2.ResponseMetadata(
            request_id=request_id,
            processing_time_ms=processing_time,
            server_version="1.0.0"
        )
        response_metadata.timestamp.FromDatetime(datetime.utcnow())
        
        # Parse status từ result
        status_data = result.get("status", {})
        status_code_str = status_data.get("code", "SUCCESS")
        status_message = status_data.get("message", "Success")
        
        # Map string code to enum
        code_map = {
            "SUCCESS": generic_data_pb2.ResponseStatus.SUCCESS,
            "PARTIAL_SUCCESS": generic_data_pb2.ResponseStatus.PARTIAL_SUCCESS,
            "ERROR": generic_data_pb2.ResponseStatus.ERROR,
            "VALIDATION_ERROR": generic_data_pb2.ResponseStatus.VALIDATION_ERROR,
            "NOT_FOUND": generic_data_pb2.ResponseStatus.NOT_FOUND,
            "UNAUTHORIZED": generic_data_pb2.ResponseStatus.UNAUTHORIZED,
            "FORBIDDEN": generic_data_pb2.ResponseStatus.FORBIDDEN,
            "TIMEOUT": generic_data_pb2.ResponseStatus.TIMEOUT,
            "INTERNAL_ERROR": generic_data_pb2.ResponseStatus.INTERNAL_ERROR
        }
        status_code = code_map.get(status_code_str, generic_data_pb2.ResponseStatus.SUCCESS)
        
        # Build error details nếu có
        error_details = []
        for error in status_data.get("errors", []):
            error_detail = generic_data_pb2.ErrorDetail(
                field=error.get("field", ""),
                code=error.get("code", ""),
                message=error.get("message", "")
            )
            if "metadata" in error:
                error_detail.metadata.update(error["metadata"])
            error_details.append(error_detail)
        
        response_status = generic_data_pb2.ResponseStatus(
            code=status_code,
            message=status_message,
            errors=error_details
        )
        
        # Detect response type
        response = generic_data_pb2.GenericResponse(
            status=response_status,
            metadata=response_metadata
        )
        
        # Check for binary response
        if "binary_data" in result:
            binary_data = base64.b64decode(result["binary_data"])
            response.binary_data = binary_data
            
            # Add metadata nếu có
            if "metadata" in result:
                for key, value in result["metadata"].items():
                    response.metadata.headers[key] = str(value)
        
        # Check for text response
        elif "text_data" in result:
            response.text_data = result["text_data"]
            
            # Add metadata nếu có
            if "metadata" in result:
                for key, value in result["metadata"].items():
                    response.metadata.headers[key] = str(value)
        
        # Default: JSON response
        elif "data" in result:
            data = result["data"]
            if data is not None:
                payload_struct = Struct()
                ParseDict(data, payload_struct)
                response.json_data.CopyFrom(payload_struct)
        
        # Handle pagination
        if "pagination" in result:
            pagination = result["pagination"]
            response.pagination.page = pagination.get("page", 1)
            response.pagination.page_size = pagination.get("page_size", 10)
            response.pagination.total_items = pagination.get("total_items", 0)
            response.pagination.total_pages = pagination.get("total_pages", 0)
            response.pagination.has_next = pagination.get("has_next", False)
            response.pagination.has_previous = pagination.get("has_previous", False)
        
        return response
    
    def _error_response(self, error_message: str, code: str, request_id: str, start_time: float):
        """Helper tạo error response"""
        processing_time = int((time.time() - start_time) * 1000)
        
        code_map = {
            "ERROR": generic_data_pb2.ResponseStatus.ERROR,
            "NOT_FOUND": generic_data_pb2.ResponseStatus.NOT_FOUND,
            "INTERNAL_ERROR": generic_data_pb2.ResponseStatus.INTERNAL_ERROR,
            "VALIDATION_ERROR": generic_data_pb2.ResponseStatus.VALIDATION_ERROR
        }
        
        response_status = generic_data_pb2.ResponseStatus(
            code=code_map.get(code, generic_data_pb2.ResponseStatus.ERROR),
            message=error_message
        )
        
        response_metadata = generic_data_pb2.ResponseMetadata(
            request_id=request_id,
            processing_time_ms=processing_time,
            server_version="1.0.0"
        )
        response_metadata.timestamp.FromDatetime(datetime.utcnow())
        
        return generic_data_pb2.GenericResponse(
            status=response_status,
            metadata=response_metadata
        )
