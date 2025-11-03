# introspector.py
import grpc
import sys
import os
from concurrent import futures

# Add generated to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generated'))

import introspection_pb2
import introspection_pb2_grpc
from google.protobuf.empty_pb2 import Empty
from service_registry import SERVICE_CLASSES, get_service_methods

class IntrospectionServicer(introspection_pb2_grpc.ServiceIntrospectionServicer):
    """
    Implementation của ServiceIntrospection
    Trả về metadata về tất cả service đã đăng ký
    """
    
    def GetAvailableServices(self, request: Empty, context):
        """
        Quét SERVICE_CLASSES registry và trả về metadata
        """
        services = []
        
        for service_name, service_class in SERVICE_CLASSES.items():
            # Lấy danh sách method
            method_names = get_service_methods(service_class)
            
            # Tạo MethodInfo cho mỗi method
            methods = [
                introspection_pb2.MethodInfo(
                    name=method_name,
                    description=getattr(
                        getattr(service_class, method_name), 
                        '__doc__', 
                        ''
                    ) or ''
                )
                for method_name in method_names
            ]
            
            # Tạo ServiceInfo
            service_info = introspection_pb2.ServiceInfo(
                name=service_name,
                methods=methods
            )
            services.append(service_info)
        
        return introspection_pb2.AvailableServicesResponse(services=services)
