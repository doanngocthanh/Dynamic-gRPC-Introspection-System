# services/base_service.py
from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid

class ServiceResponse:
    """Chuẩn hóa response structure"""
    
    @staticmethod
    def success(data: Any, message: str = "Success", metadata: Optional[Dict] = None) -> Dict:
        """Tạo success response"""
        return {
            "status": {
                "code": "SUCCESS",
                "message": message
            },
            "data": data,
            "metadata": metadata or {}
        }
    
    @staticmethod
    def error(message: str, code: str = "ERROR", errors: Optional[List[Dict]] = None) -> Dict:
        """Tạo error response"""
        return {
            "status": {
                "code": code,
                "message": message,
                "errors": errors or []
            },
            "data": None
        }
    
    @staticmethod
    def validation_error(errors: List[Dict]) -> Dict:
        """Tạo validation error response"""
        return {
            "status": {
                "code": "VALIDATION_ERROR",
                "message": "Validation failed",
                "errors": errors
            },
            "data": None
        }
    
    @staticmethod
    def not_found(resource: str, identifier: Any) -> Dict:
        """Tạo not found response"""
        return {
            "status": {
                "code": "NOT_FOUND",
                "message": f"{resource} with identifier '{identifier}' not found"
            },
            "data": None
        }
    
    @staticmethod
    def paginated(items: List, page: int, page_size: int, total: int) -> Dict:
        """Tạo paginated response"""
        total_pages = (total + page_size - 1) // page_size
        return {
            "status": {
                "code": "SUCCESS",
                "message": "Success"
            },
            "data": {
                "items": items
            },
            "pagination": {
                "page": page,
                "page_size": page_size,
                "total_items": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_previous": page > 1
            }
        }

class BaseService:
    """Base class với utility methods"""
    
    def __init__(self):
        self.response = ServiceResponse()
    
    def validate_required_fields(self, data: Dict, required_fields: List[str]) -> Optional[List[Dict]]:
        """Validate required fields"""
        errors = []
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == "":
                errors.append({
                    "field": field,
                    "code": "REQUIRED",
                    "message": f"Field '{field}' is required"
                })
        return errors if errors else None
