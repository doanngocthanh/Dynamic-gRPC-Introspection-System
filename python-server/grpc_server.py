# grpc_server.py
import grpc
from concurrent import futures
import time
import sys
import os

# Add generated to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'generated'))

# Import servicers
from dispatcher import DispatcherServicer
from introspector import IntrospectionServicer

# Import generated stubs
import generic_data_pb2_grpc
import introspection_pb2_grpc

# AUTO-DISCOVERY: Tự động tìm và load tất cả services
from service_registry import auto_discover_services, SERVICE_CLASSES

def serve():
    """Khởi động gRPC server với auto-discovery"""
    
    # 🔥 TỰ ĐỘNG KHÁM PHÁ VÀ ĐĂNG KÝ TẤT CẢ SERVICE
    print("=" * 60)
    auto_discover_services('services')  # Quét thư mục services/
    print("=" * 60)
    
    # Kiểm tra nếu không tìm thấy service nào
    if not SERVICE_CLASSES:
        print("⚠️  Warning: No services found! Please check services/ directory")
    
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Đăng ký Dispatcher Service
    generic_data_pb2_grpc.add_DispatcherServiceServicer_to_server(
        DispatcherServicer(), server
    )
    
    # Đăng ký Introspection Service
    introspection_pb2_grpc.add_ServiceIntrospectionServicer_to_server(
        IntrospectionServicer(), server
    )
    
    # Listen on port
    server.add_insecure_port('[::]:50051')
    server.start()
    
    print("\n🚀 gRPC Server started on port 50051")
    print(f"📋 Registered {len(SERVICE_CLASSES)} service(s):")
    for service_name in SERVICE_CLASSES.keys():
        print(f"   ✓ {service_name}")
    print("\n💡 To add new service: Just create a new file in services/ with @grpc_service decorator")
    print("   Server will auto-discover it on next restart!\n")
    
    try:
        while True:
            time.sleep(86400)  # Keep alive
    except KeyboardInterrupt:
        print("\n👋 Shutting down server...")
        server.stop(0)

if __name__ == '__main__':
    serve()
