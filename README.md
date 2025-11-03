# 🚀 Dynamic gRPC Introspection System

## ✅ Project Setup Complete!

Dự án đã được tạo thành công với cấu trúc hoàn chỉnh. Bạn có thể bắt đầu ngay bằng cách chạy các lệnh sau:

### 🔨 Quick Start

#### Bước 1: Build Python Server

```bash
# Windows
build-python.bat

# Linux/Mac
chmod +x build-python.sh
./build-python.sh
```

#### Bước 2: Chạy Python Server

```bash
# Windows
run-server.bat

# Linux/Mac
chmod +x run-server.sh
./run-server.sh
```

#### Bước 3: Chạy Java Client (Terminal mới)

```bash
# Windows
run-client.bat

# Linux/Mac
chmod +x run-client.sh
./run-client.sh
```

### 📁 Cấu Trúc Dự Án

```
grpc2/
├── protos/                          # Protocol Buffer definitions
│   ├── generic_data.proto          # Generic request/response format
│   └── introspection.proto         # Service discovery protocol
│
├── python-server/                   # Python gRPC Server
│   ├── services/                    # ← Thêm service mới ở đây!
│   │   ├── base_service.py         # Base class
│   │   ├── user_service.py         # User management
│   │   ├── product_service.py      # Product management
│   │   └── order_service.py        # Order management
│   ├── generated/                   # Auto-generated protobuf code
│   ├── service_registry.py         # Auto-discovery system
│   ├── dispatcher.py               # Request dispatcher
│   ├── introspector.py             # Service introspection
│   ├── grpc_server.py              # Main server
│   ├── requirements.txt            # Dependencies
│   └── README.md                   # Python server docs
│
├── java-client/                     # Java gRPC Client
│   ├── src/main/java/
│   │   └── com/yourcompany/grpc/
│   │       ├── client/
│   │       │   └── IntrospectionClient.java
│   │       ├── proxy/
│   │       │   └── DynamicServiceProxy.java
│   │       └── MainClient.java
│   ├── build.gradle                # Gradle build config
│   └── README.md                   # Java client docs
│
├── build-python.bat/sh             # Build scripts
├── run-server.bat/sh               # Server run scripts
├── run-client.bat/sh               # Client run scripts
├── BUILD_AND_RUN.md                # Detailed build guide
└── README.MD                       # This file
```

### 🎯 Tính Năng Chính

#### ✨ Dynamic Service Discovery
- Server tự động scan và đăng ký services từ thư mục `services/`
- Client tự động phát hiện services mà không cần biên dịch lại stub
- Thêm service mới chỉ cần tạo file Python với decorator `@grpc_service`

#### 🔄 Auto-Registration
- Không cần sửa config hay code khi thêm service mới
- Server tự động load tất cả `.py` files trong `services/`
- Hot-reload ready (chỉ cần restart server)

#### 📊 Multi-Type Data Support
- **JSON data**: Default cho CRUD operations
- **Binary data**: Upload/download files, images
- **Text data**: Export CSV, XML, logs
- **Multi-part**: Mixed content (file + metadata)
- **Pagination**: Built-in pagination support
- **Validation**: Structured error responses

#### 🎯 Standardized Protocol
- Response status codes (SUCCESS, ERROR, VALIDATION_ERROR, etc.)
- Consistent error format với field-level validation
- Request/response metadata (timing, request ID, etc.)

### 📚 Hướng Dẫn Chi Tiết

- **Python Server**: Xem `python-server/README.md`
- **Java Client**: Xem `java-client/README.md`
- **Build & Deploy**: Xem `BUILD_AND_RUN.md`
- **Full Documentation**: Đọc tiếp phần dưới của file này

---

# 🚀 Dynamic gRPC Introspection System

## 📋 Tổng Quan Dự Án

### Mục Tiêu
Xây dựng hệ thống gRPC động cho phép:
- **Python Server** tự định nghĩa service và method
- **Java Client** tự động khám phá (discover) và gọi các service mà **không cần biên dịch lại stub** cho từng service cụ thể

### Ý Tưởng Cốt Lõi
Thay vì mô hình truyền thống (mỗi service cần một stub riêng), hệ thống này sử dụng:
1. **Generic Dispatcher**: Một service chung xử lý mọi request
2. **Introspection Service**: Cung cấp metadata về các service có sẵn
3. **Dynamic Proxy**: Client tự động tạo proxy dựa trên metadata

---

## 💡 Best Practices & Tips

### 1. Naming Conventions

**Python (snake_case):**
```python
@grpc_service
class UserService:
    def get_user_by_id(self, request_data: dict) -> dict:
        pass
    
    def create_new_user(self, request_data: dict) -> dict:
        pass
```

**Java (camelCase) - Tự động convert:**
```java
// Java client tự động convert camelCase → snake_case
userService.getUserById(request);     // → "get_user_by_id"
userService.createNewUser(request);   // → "create_new_user"
```

### 2. Error Handling

**Python Server:**
```python
@grpc_service
class UserService:
    def get_user_by_id(self, request_data: dict) -> dict:
        try:
            user_id = request_data.get("id")
            if not user_id:
                return {"error": "MISSING_ID", "message": "User ID is required"}
            
            user = self.db.get_user(user_id)
            if not user:
                return {"error": "NOT_FOUND", "message": f"User {user_id} not found"}
            
            return {"success": True, "data": user}
            
        except Exception as e:
            # Dispatcher sẽ catch và trả về ERROR status
            raise ValueError(f"Failed to get user: {str(e)}")
```

**Java Client:**
```java
try {
    Map<String, Object> response = DynamicServiceProxy.callMethod(
        "UserService", "get_user_by_id", request, channel
    );
    
    if (response.containsKey("error")) {
        System.err.println("Business error: " + response.get("message"));
    } else {
        // Success
        Map<String, Object> user = (Map) response.get("data");
        System.out.println("User: " + user.get("name"));
    }
    
} catch (RuntimeException e) {
    System.err.println("RPC error: " + e.getMessage());
}
```

### 3. Data Validation

**Sử dụng Pydantic cho validation:**
```python
from pydantic import BaseModel, validator
from service_registry import grpc_service

class CreateUserRequest(BaseModel):
    name: str
    email: str
    age: int
    
    @validator('age')
    def validate_age(cls, v):
        if v < 18:
            raise ValueError('User must be 18 or older')
        return v

@grpc_service
class UserService:
    def create_user(self, request_data: dict) -> dict:
        try:
            # Validate input
            validated = CreateUserRequest(**request_data)
            
            # Business logic
            user_id = self.db.insert_user(validated.dict())
            return {"success": True, "user_id": user_id}
            
        except ValidationError as e:
            return {"error": "VALIDATION_ERROR", "details": e.errors()}
```

### 4. Logging & Monitoring

**Python Server:**
```python
import logging
from functools import wraps

logger = logging.getLogger(__name__)

def log_execution(func):
    @wraps(func)
    def wrapper(self, request_data: dict) -> dict:
        logger.info(f"Executing {func.__name__} with data: {request_data}")
        try:
            result = func(self, request_data)
            logger.info(f"{func.__name__} completed successfully")
            return result
        except Exception as e:
            logger.error(f"{func.__name__} failed: {str(e)}")
            raise
    return wrapper

@grpc_service
class UserService:
    @log_execution
    def get_user_by_id(self, request_data: dict) -> dict:
        # Implementation
        pass
```

### 5. Caching Strategy

**Implement caching trong Dispatcher:**
```python
from functools import lru_cache
import hashlib
import json

class DispatcherServicer(generic_data_pb2_grpc.DispatcherServiceServicer):
    def __init__(self):
        self.service_instances = {
            name: cls() for name, cls in SERVICE_CLASSES.items()
        }
        self.cache = {}  # Simple in-memory cache
    
    def _get_cache_key(self, service_name, method_name, payload):
        data_str = json.dumps(payload, sort_keys=True)
        return f"{service_name}:{method_name}:{hashlib.md5(data_str.encode()).hexdigest()}"
    
    def Dispatch(self, request, context):
        # Check cache for read operations
        if request.method_name.startswith('get_') or request.method_name.startswith('list_'):
            cache_key = self._get_cache_key(
                request.service_name, 
                request.method_name, 
                MessageToDict(request.payload)
            )
            if cache_key in self.cache:
                logger.info(f"Cache hit: {cache_key}")
                return self.cache[cache_key]
        
        # Execute method
        response = self._execute_method(request)
        
        # Store in cache
        if response.status == "SUCCESS":
            self.cache[cache_key] = response
        
        return response
```

### 6. Testing

**Python Unit Test:**
```python
import unittest
from services.user_service import UserService

class TestUserService(unittest.TestCase):
    def setUp(self):
        self.service = UserService()
    
    def test_get_user_by_id(self):
        request = {"id": 1}
        response = self.service.get_user_by_id(request)
        
        self.assertIn("user_id", response)
        self.assertEqual(response["user_id"], 1)
    
    def test_user_not_found(self):
        request = {"id": 999}
        response = self.service.get_user_by_id(request)
        
        self.assertIn("error", response)
```

**Java Integration Test:**
```java
@Test
public void testDynamicServiceDiscovery() {
    IntrospectionClient client = new IntrospectionClient("localhost", 50051);
    Map<String, List<String>> services = client.discoverServices();
    
    assertTrue(services.containsKey("UserService"));
    assertTrue(services.get("UserService").contains("get_user_by_id"));
}

@Test
public void testDynamicMethodCall() {
    Map<String, Object> request = Map.of("id", 1);
    Map<String, Object> response = DynamicServiceProxy.callMethod(
        "UserService", "get_user_by_id", request, channel
    );
    
    assertEquals(1, response.get("user_id"));
    assertNotNull(response.get("name"));
}
```

### 7. Security Considerations

**Implement authentication trong Dispatcher:**
```python
class DispatcherServicer(generic_data_pb2_grpc.DispatcherServiceServicer):
    def Dispatch(self, request, context):
        # Extract metadata từ context
        metadata = dict(context.invocation_metadata())
        auth_token = metadata.get('authorization', '')
        
        # Validate token
        if not self._validate_token(auth_token):
            context.abort(grpc.StatusCode.UNAUTHENTICATED, "Invalid token")
        
        # Check permissions
        if not self._check_permission(auth_token, request.service_name, request.method_name):
            context.abort(grpc.StatusCode.PERMISSION_DENIED, "Access denied")
        
        # Continue with dispatch
        return self._execute_method(request)
```

**Java Client với Authentication:**
```java
ManagedChannel channel = ManagedChannelBuilder
    .forAddress("localhost", 50051)
    .usePlaintext()
    .build();

Metadata headers = new Metadata();
Metadata.Key<String> authKey = Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER);
headers.put(authKey, "Bearer YOUR_TOKEN_HERE");

DispatcherServiceGrpc.DispatcherServiceBlockingStub authenticatedStub = 
    DispatcherServiceGrpc.newBlockingStub(channel)
        .withInterceptors(MetadataUtils.newAttachHeadersInterceptor(headers));
```

---

## 🔧 Troubleshooting

### Issue 1: Service không được auto-discover

**Triệu chứng:** Service mới không xuất hiện trong danh sách

**Giải pháp:**
1. Kiểm tra file có trong thư mục `services/` không
2. Kiểm tra decorator `@grpc_service` đã được thêm chưa
3. Kiểm tra syntax error trong file Python
4. Restart server và xem log output

```bash
# Check console output khi start server
🔍 Auto-discovering services in 'services' package...
   📦 Importing: services.your_new_service  ← Có thấy dòng này không?
✅ Registered service: YourNewService       ← Có thấy dòng này không?
```

### Issue 2: Method không được gọi được

**Triệu chứng:** `Method 'xxx' not found in service 'YYY'`

**Giải pháp:**
1. Kiểm tra tên method có đúng không (snake_case)
2. Method phải là public (không bắt đầu bằng `_`)
3. Method phải có đúng signature: `def method_name(self, request_data: dict) -> dict`

### Issue 3: Struct conversion error

**Triệu chứng:** Error khi convert Java object sang Protobuf Struct

**Giải pháp:**
1. Đảm bảo Java object có getters/setters chuẩn
2. Hoặc dùng Map trực tiếp:
```java
Map<String, Object> request = Map.of(
    "id", 1,
    "name", "Alice"
);
```

### Issue 4: Performance issues

**Triệu chứng:** Response chậm

**Giải pháp:**
1. Implement caching (xem section 5)
2. Use connection pooling
3. Enable gRPC compression:
```python
server = grpc.server(
    futures.ThreadPoolExecutor(max_workers=10),
    compression=grpc.Compression.Gzip
)
```

---

## 🏗️ Kiến Trúc Tổng Thể

```
┌─────────────────────────────────────────────────────────────┐
│                        Java Client                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  1. Gọi ServiceIntrospection.GetAvailableServices()  │   │
│  │     → Nhận metadata (ServiceInfo, MethodInfo)        │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  2. Tạo Dynamic Proxy từ metadata                    │   │
│  │     → UserServiceProxy, ProductServiceProxy, ...     │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  3. Gọi method qua Proxy                             │   │
│  │     userProxy.getUserById(1)                         │   │
│  │     ↓                                                 │   │
│  │     DispatcherService.Dispatch(GenericRequest)       │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↕ gRPC
┌─────────────────────────────────────────────────────────────┐
│                       Python Server                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  ServiceIntrospection                                │   │
│  │  • Quét SERVICE_CLASSES registry                     │   │
│  │  • Dùng inspect.getmembers() lấy method              │   │
│  │  • Trả về AvailableServicesResponse                  │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  DispatcherService                                   │   │
│  │  • Nhận GenericRequest                               │   │
│  │  • Tìm service class trong SERVICE_CLASSES           │   │
│  │  • Dùng getattr() gọi method                         │   │
│  │  • Trả về GenericResponse                            │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Business Services (Auto-registered)                 │   │
│  │  @grpc_service                                       │   │
│  │  class UserService:                                  │   │
│  │      def get_user_by_id(data: dict) -> dict          │   │
│  │      def create_user(data: dict) -> dict             │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📐 PHASE 1: Định Nghĩa Protocol Buffers (Enhanced)

### 1.1 File `generic_data.proto` - Chuẩn hóa Request/Response

**Mục đích**: Định nghĩa cấu trúc dữ liệu chung với khả năng truyền mọi loại dữ liệu

```protobuf
// generic_data.proto
syntax = "proto3";

package grpc.dynamic;

import "google/protobuf/struct.proto";
import "google/protobuf/any.proto";
import "google/protobuf/timestamp.proto";

// ============= CHUẨN HÓA REQUEST =============

message GenericRequest {
    // Routing information
    string service_name = 1;              // VD: "UserService"
    string method_name = 2;               // VD: "get_user_by_id"
    
    // Request metadata
    RequestMetadata metadata = 3;
    
    // Payload data (chọn 1 trong các loại)
    oneof payload {
        google.protobuf.Struct json_data = 4;      // JSON-like data
        bytes binary_data = 5;                      // File, image, binary
        string text_data = 6;                       // Plain text
        google.protobuf.Any proto_data = 7;        // Protobuf message
    }
    
    // Multi-part data (cho upload nhiều file)
    repeated DataPart parts = 8;
}

message RequestMetadata {
    string request_id = 1;                         // Unique request ID
    google.protobuf.Timestamp timestamp = 2;       // Request time
    map<string, string> headers = 3;               // Custom headers (auth, correlation-id, etc.)
    string client_id = 4;                          // Client identifier
    string trace_id = 5;                           // Distributed tracing
    int32 timeout_ms = 6;                          // Request timeout
}

message DataPart {
    string name = 1;                               // Field name (VD: "avatar", "document")
    string content_type = 2;                       // MIME type (VD: "image/jpeg", "application/pdf")
    oneof data {
        bytes binary = 3;                          // Binary content
        google.protobuf.Struct json = 4;          // JSON content
        string text = 5;                           // Text content
    }
    map<string, string> metadata = 6;             // Additional metadata (filename, size, etc.)
}

// ============= CHUẨN HÓA RESPONSE =============

message GenericResponse {
    // Status information
    ResponseStatus status = 1;
    
    // Response metadata
    ResponseMetadata metadata = 2;
    
    // Payload data (chọn 1 trong các loại)
    oneof payload {
        google.protobuf.Struct json_data = 3;      // JSON-like data
        bytes binary_data = 4;                      // File, image, binary
        string text_data = 5;                       // Plain text
        google.protobuf.Any proto_data = 6;        // Protobuf message
    }
    
    // Multi-part response (cho download nhiều file)
    repeated DataPart parts = 7;
    
    // Pagination (nếu có)
    PaginationInfo pagination = 8;
}

message ResponseStatus {
    enum Code {
        SUCCESS = 0;
        PARTIAL_SUCCESS = 1;
        ERROR = 2;
        VALIDATION_ERROR = 3;
        NOT_FOUND = 4;
        UNAUTHORIZED = 5;
        FORBIDDEN = 6;
        TIMEOUT = 7;
        INTERNAL_ERROR = 8;
    }
    
    Code code = 1;
    string message = 2;                            // Human-readable message
    repeated ErrorDetail errors = 3;               // Detailed errors (for validation)
}

message ErrorDetail {
    string field = 1;                              // Field name that caused error
    string code = 2;                               // Error code (VD: "REQUIRED", "INVALID_FORMAT")
    string message = 3;                            // Error description
    map<string, string> metadata = 4;             // Additional context
}

message ResponseMetadata {
    string request_id = 1;                         // Echo request ID
    google.protobuf.Timestamp timestamp = 2;       // Response time
    int64 processing_time_ms = 3;                  // Server processing time
    string server_version = 4;                     // API version
    map<string, string> headers = 5;               // Custom headers
}

message PaginationInfo {
    int32 page = 1;                                // Current page (1-based)
    int32 page_size = 2;                           // Items per page
    int64 total_items = 3;                         // Total items count
    int32 total_pages = 4;                         // Total pages
    bool has_next = 5;                             // Has next page
    bool has_previous = 6;                         // Has previous page
}

// ============= DISPATCHER SERVICE =============

service DispatcherService {
    // Unary call (request-response)
    rpc Dispatch (GenericRequest) returns (GenericResponse);
    
    // Server streaming (VD: download file chunk by chunk)
    rpc DispatchServerStream (GenericRequest) returns (stream GenericResponse);
    
    // Client streaming (VD: upload file chunk by chunk)
    rpc DispatchClientStream (stream GenericRequest) returns (GenericResponse);
    
    // Bidirectional streaming (VD: real-time chat)
    rpc DispatchBidiStream (stream GenericRequest) returns (stream GenericResponse);
}
```

**Giải thích các loại payload**:
1. **json_data**: Dữ liệu JSON thông thường (object, array)
2. **binary_data**: File nhị phân (image, PDF, video, etc.)
3. **text_data**: Plain text (CSV, XML, log file)
4. **proto_data**: Protobuf message đã định nghĩa
5. **parts**: Multi-part data (upload nhiều file cùng lúc)

### 1.2 File `introspection.proto`

**Mục đích**: Cho phép client khám phá các service có sẵn

```protobuf
// introspection.proto
syntax = "proto3";

package grpc.dynamic;

import "google/protobuf/empty.proto";

// Thông tin về một method
message MethodInfo {
    string name = 1;                   // Tên method (VD: "get_user_by_id")
    string description = 2;            // Mô tả (optional)
}

// Thông tin về một service
message ServiceInfo {
    string name = 1;                   // Tên service (VD: "UserService")
    repeated MethodInfo methods = 2;   // Danh sách method
}

// Response chứa tất cả service
message AvailableServicesResponse {
    repeated ServiceInfo services = 1;
}

// Service introspection
service ServiceIntrospection {
    rpc GetAvailableServices (google.protobuf.Empty) 
        returns (AvailableServicesResponse);
}
```

**Workflow**:
1. Client gọi `GetAvailableServices()`
2. Server trả về metadata đầy đủ
3. Client build dynamic proxy từ metadata

---

## 🐍 PHASE 2: Python Server Implementation

### 2.1 Service Registry & Auto-Discovery

**File**: `service_registry.py`

```python
# service_registry.py
import inspect
import importlib
import os
import pkgutil
from typing import Dict, Type
from pathlib import Path

# Global registry lưu tất cả service classes
SERVICE_CLASSES: Dict[str, Type] = {}

def grpc_service(cls):
    """
    Decorator đánh dấu class là gRPC service
    Tự động đăng ký vào registry
    """
    SERVICE_CLASSES[cls.__name__] = cls
    print(f"✅ Registered service: {cls.__name__}")
    return cls

def get_service_methods(service_class: Type) -> list:
    """
    Lấy danh sách method của service (không bao gồm magic methods)
    """
    return [
        name for name, method in inspect.getmembers(service_class)
        if callable(method) and not name.startswith('_')
    ]

def auto_discover_services(services_package='services'):
    """
    TỰ ĐỘNG tìm và import tất cả module trong thư mục services/
    Trigger @grpc_service decorator để đăng ký
    """
    print(f"🔍 Auto-discovering services in '{services_package}' package...")
    
    try:
        # Import package
        package = importlib.import_module(services_package)
        package_path = Path(package.__file__).parent
        
        # Duyệt tất cả file .py trong thư mục
        for importer, module_name, is_pkg in pkgutil.iter_modules([str(package_path)]):
            if not is_pkg and not module_name.startswith('_'):
                full_module_name = f"{services_package}.{module_name}"
                print(f"   📦 Importing: {full_module_name}")
                
                try:
                    importlib.import_module(full_module_name)
                except Exception as e:
                    print(f"   ⚠️  Failed to import {full_module_name}: {e}")
        
        print(f"✨ Discovery complete! Found {len(SERVICE_CLASSES)} service(s)")
        
    except Exception as e:
        print(f"❌ Auto-discovery failed: {e}")
```

### 2.2 Business Services (Với cấu trúc chuẩn hóa)

**File**: `services/__init__.py`
```python
# services/__init__.py
# File này có thể để trống, chỉ cần để đánh dấu đây là Python package
```

**File**: `services/base_service.py` - Base class cho tất cả services

```python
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
```

**File**: `services/user_service.py` - Sử dụng cấu trúc chuẩn

```python
from service_registry import grpc_service
from services.base_service import BaseService
import base64
from typing import Dict, Any

@grpc_service
class UserService(BaseService):
    """Service quản lý user với đầy đủ data types"""
    
    def get_user_by_id(self, request_data: Dict[str, Any]) -> Dict:
        """
        Lấy thông tin user theo ID
        
        Input JSON:
        {
            "id": 1
        }
        
        Output JSON:
        {
            "status": {"code": "SUCCESS", "message": "User found"},
            "data": {
                "user_id": 1,
                "name": "Alice",
                "email": "alice@example.com",
                "avatar_url": "https://..."
            }
        }
        """
        # Validate
        errors = self.validate_required_fields(request_data, ["id"])
        if errors:
            return self.response.validation_error(errors)
        
        user_id = request_data.get("id")
        
        # Giả lập database lookup
        users_db = {
            1: {
                "user_id": 1, 
                "name": "Alice", 
                "email": "alice@example.com",
                "avatar_url": "https://example.com/avatar/alice.jpg",
                "created_at": "2024-01-15T10:30:00Z"
            },
            2: {
                "user_id": 2, 
                "name": "Bob", 
                "email": "bob@example.com",
                "avatar_url": "https://example.com/avatar/bob.jpg",
                "created_at": "2024-02-20T14:45:00Z"
            }
        }
        
        if user_id in users_db:
            return self.response.success(
                data=users_db[user_id],
                message="User found successfully"
            )
        else:
            return self.response.not_found("User", user_id)
    
    def create_user(self, request_data: Dict[str, Any]) -> Dict:
        """
        Tạo user mới
        
        Input JSON:
        {
            "name": "Charlie",
            "email": "charlie@example.com",
            "age": 25
        }
        """
        # Validate required fields
        errors = self.validate_required_fields(request_data, ["name", "email"])
        if errors:
            return self.response.validation_error(errors)
        
        # Additional validation
        age = request_data.get("age")
        if age and age < 18:
            return self.response.validation_error([{
                "field": "age",
                "code": "INVALID_VALUE",
                "message": "User must be at least 18 years old"
            }])
        
        # Giả lập tạo user
        new_user = {
            "id": 100,
            "name": request_data["name"],
            "email": request_data["email"],
            "age": age,
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        
        return self.response.success(
            data=new_user,
            message=f"User '{request_data['name']}' created successfully"
        )
    
    def list_users(self, request_data: Dict[str, Any]) -> Dict:
        """
        Liệt kê users với pagination
        
        Input JSON:
        {
            "page": 1,
            "page_size": 10,
            "search": "ali"  (optional)
        }
        """
        page = request_data.get("page", 1)
        page_size = request_data.get("page_size", 10)
        search = request_data.get("search", "").lower()
        
        # Giả lập database
        all_users = [
            {"id": 1, "name": "Alice", "email": "alice@example.com"},
            {"id": 2, "name": "Bob", "email": "bob@example.com"},
            {"id": 3, "name": "Charlie", "email": "charlie@example.com"},
            {"id": 4, "name": "Diana", "email": "diana@example.com"},
            {"id": 5, "name": "Eve", "email": "eve@example.com"}
        ]
        
        # Filter by search
        if search:
            filtered_users = [
                u for u in all_users 
                if search in u["name"].lower() or search in u["email"].lower()
            ]
        else:
            filtered_users = all_users
        
        # Pagination
        total = len(filtered_users)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_users = filtered_users[start_idx:end_idx]
        
        return self.response.paginated(
            items=page_users,
            page=page,
            page_size=page_size,
            total=total
        )
    
    def upload_avatar(self, request_data: Dict[str, Any]) -> Dict:
        """
        Upload avatar (binary data)
        
        Input (từ DataPart):
        {
            "user_id": 1,
            "avatar": {
                "binary": "base64_encoded_image_data",
                "content_type": "image/jpeg",
                "filename": "avatar.jpg"
            }
        }
        """
        errors = self.validate_required_fields(request_data, ["user_id", "avatar"])
        if errors:
            return self.response.validation_error(errors)
        
        user_id = request_data["user_id"]
        avatar_data = request_data["avatar"]
        
        # Decode base64 (nếu cần)
        if isinstance(avatar_data.get("binary"), str):
            try:
                binary_data = base64.b64decode(avatar_data["binary"])
            except Exception as e:
                return self.response.error(f"Invalid base64 data: {str(e)}", "INVALID_DATA")
        else:
            binary_data = avatar_data.get("binary", b"")
        
        # Validate file size (giả lập)
        file_size = len(binary_data)
        if file_size > 5 * 1024 * 1024:  # 5MB
            return self.response.validation_error([{
                "field": "avatar",
                "code": "FILE_TOO_LARGE",
                "message": "Avatar size must not exceed 5MB"
            }])
        
        # Validate content type
        content_type = avatar_data.get("content_type", "")
        if not content_type.startswith("image/"):
            return self.response.validation_error([{
                "field": "avatar",
                "code": "INVALID_TYPE",
                "message": "Only image files are allowed"
            }])
        
        # Giả lập lưu file
        file_path = f"/uploads/avatars/user_{user_id}_{avatar_data.get('filename', 'avatar.jpg')}"
        
        return self.response.success(
            data={
                "user_id": user_id,
                "avatar_url": f"https://example.com{file_path}",
                "file_size": file_size,
                "content_type": content_type
            },
            message="Avatar uploaded successfully"
        )
    
    def download_avatar(self, request_data: Dict[str, Any]) -> Dict:
        """
        Download avatar (trả về binary data)
        
        Input JSON:
        {
            "user_id": 1
        }
        
        Output: Binary response với metadata
        """
        errors = self.validate_required_fields(request_data, ["user_id"])
        if errors:
            return self.response.validation_error(errors)
        
        user_id = request_data["user_id"]
        
        # Giả lập đọc file
        # Trong thực tế sẽ đọc từ filesystem hoặc S3
        fake_image_data = b"fake_image_binary_data_here"
        
        # Trả về với marker để Dispatcher biết đây là binary response
        return {
            "status": {
                "code": "SUCCESS",
                "message": "Avatar retrieved"
            },
            "data": None,
            "binary_data": base64.b64encode(fake_image_data).decode('utf-8'),
            "metadata": {
                "content_type": "image/jpeg",
                "filename": f"user_{user_id}_avatar.jpg",
                "size": len(fake_image_data)
            }
        }
    
    def export_users_csv(self, request_data: Dict[str, Any]) -> Dict:
        """
        Export users as CSV (text data)
        
        Output: Text response
        """
        # Giả lập tạo CSV
        csv_content = "id,name,email\n"
        csv_content += "1,Alice,alice@example.com\n"
        csv_content += "2,Bob,bob@example.com\n"
        csv_content += "3,Charlie,charlie@example.com\n"
        
        return {
            "status": {
                "code": "SUCCESS",
                "message": "CSV exported"
            },
            "data": None,
            "text_data": csv_content,
            "metadata": {
                "content_type": "text/csv",
                "filename": "users_export.csv",
                "size": len(csv_content)
            }
        }
```

**File**: `services/product_service.py`

```python
from service_registry import grpc_service

@grpc_service  # ← Tự động đăng ký!
class ProductService:
    """Service quản lý sản phẩm"""
    
    def get_product(self, request_data: dict) -> dict:
        product_id = request_data.get("id")
        return {
            "product_id": product_id,
            "name": "Sample Product",
            "price": 99.99
        }
    
    def search_products(self, request_data: dict) -> dict:
        query = request_data.get("query", "")
        return {
            "results": [
                {"id": 1, "name": "Product A", "price": 50.0},
                {"id": 2, "name": "Product B", "price": 75.0}
            ],
            "count": 2
        }
```

**File**: `services/order_service.py` ← THÊM SERVICE MỚI CHỈ CẦN TẠO FILE!

```python
from service_registry import grpc_service

@grpc_service  # ← Không cần sửa code nào khác!
class OrderService:
    """Service quản lý đơn hàng - Tự động được phát hiện"""
    
    def create_order(self, request_data: dict) -> dict:
        user_id = request_data.get("user_id")
        items = request_data.get("items", [])
        return {
            "order_id": 12345,
            "status": "created",
            "total": 199.98
        }
    
    def get_order_status(self, request_data: dict) -> dict:
        order_id = request_data.get("order_id")
        return {
            "order_id": order_id,
            "status": "shipped",
            "tracking_number": "TRACK123"
        }
```

**💡 Cách thêm service mới**:
1. Tạo file mới trong `services/` (ví dụ: `payment_service.py`)
2. Thêm decorator `@grpc_service` lên class
3. Restart server → Tự động nhận diện!
4. Java client gọi `discoverServices()` sẽ thấy service mới ngay!

### 2.3 Introspection Service Implementation

**File**: `introspector.py`

```python
import grpc
from concurrent import futures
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
```

### 2.4 Dispatcher Service Implementation (Enhanced)

**File**: `dispatcher.py`

```python
import grpc
import json
import base64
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
```

### 2.5 gRPC Server Main (Auto-Discovery)

**File**: `grpc_server.py`

```python
import grpc
from concurrent import futures
import time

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
```

**Cách hoạt động**:
1. Khi server khởi động, `auto_discover_services('services')` tự động quét thư mục `services/`
2. Import tất cả file `.py` (trừ `__init__.py`)
3. Decorator `@grpc_service` tự động trigger khi class được define
4. Service được thêm vào `SERVICE_CLASSES` registry
5. Không cần sửa code nào khác!

---

## ☕ PHASE 3: Java Client Implementation

### 3.1 Introspection Client

**File**: `IntrospectionClient.java`

```java
package com.yourcompany.grpc.client;

import grpc.dynamic.Introspection.*;
import grpc.dynamic.ServiceIntrospectionGrpc;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;
import com.google.protobuf.Empty;

import java.util.List;
import java.util.Map;
import java.util.HashMap;

public class IntrospectionClient {
    private final ManagedChannel channel;
    private final ServiceIntrospectionGrpc.ServiceIntrospectionBlockingStub stub;
    
    public IntrospectionClient(String host, int port) {
        this.channel = ManagedChannelBuilder
            .forAddress(host, port)
            .usePlaintext()
            .build();
        this.stub = ServiceIntrospectionGrpc.newBlockingStub(channel);
    }
    
    /**
     * Lấy metadata của tất cả service
     * @return Map<ServiceName, List<MethodName>>
     */
    public Map<String, List<String>> discoverServices() {
        AvailableServicesResponse response = stub.getAvailableServices(
            Empty.getDefaultInstance()
        );
        
        Map<String, List<String>> serviceMap = new HashMap<>();
        
        for (ServiceInfo serviceInfo : response.getServicesList()) {
            List<String> methods = serviceInfo.getMethodsList()
                .stream()
                .map(MethodInfo::getName)
                .collect(Collectors.toList());
            
            serviceMap.put(serviceInfo.getName(), methods);
        }
        
        return serviceMap;
    }
    
    public void shutdown() {
        channel.shutdown();
    }
}
```

### 3.2 Dynamic Proxy Generator (Enhanced - Multi-type support)

**File**: `DynamicServiceProxy.java`

```java
package com.yourcompany.grpc.proxy;

import grpc.dynamic.GenericData.*;
import grpc.dynamic.DispatcherServiceGrpc;
import com.google.protobuf.Struct;
import com.google.protobuf.Value;
import com.google.protobuf.ByteString;
import com.google.protobuf.Timestamp;
import com.google.gson.Gson;
import io.grpc.ManagedChannel;

import java.lang.reflect.*;
import java.util.*;
import java.time.Instant;

public class DynamicServiceProxy {
    private final String serviceName;
    private final ManagedChannel channel;
    private final DispatcherServiceGrpc.DispatcherServiceBlockingStub dispatcherStub;
    private final Gson gson = new Gson();
    
    public DynamicServiceProxy(String serviceName, ManagedChannel channel) {
        this.serviceName = serviceName;
        this.channel = channel;
        this.dispatcherStub = DispatcherServiceGrpc.newBlockingStub(channel);
    }
    
    /**
     * GỌI METHOD VỚI JSON DATA (default)
     */
    public static Map<String, Object> callMethod(String serviceName,
                                                 String methodName,
                                                 Map<String, Object> jsonData,
                                                 ManagedChannel channel) {
        GenericRequest.Builder requestBuilder = GenericRequest.newBuilder()
            .setServiceName(serviceName)
            .setMethodName(methodName);
        
        // Add metadata
        requestBuilder.setMetadata(
            RequestMetadata.newBuilder()
                .setRequestId(UUID.randomUUID().toString())
                .setTimestamp(Timestamp.newBuilder()
                    .setSeconds(Instant.now().getEpochSecond()))
                .setClientId("java-client")
                .build()
        );
        
        // Convert JSON data to Struct
        Struct.Builder structBuilder = Struct.newBuilder();
        fillStruct(structBuilder, jsonData);
        requestBuilder.setJsonData(structBuilder.build());
        
        // Call dispatcher
        DispatcherServiceGrpc.DispatcherServiceBlockingStub stub = 
            DispatcherServiceGrpc.newBlockingStub(channel);
        GenericResponse response = stub.dispatch(requestBuilder.build());
        
        // Parse response
        return parseResponse(response);
    }
    
    /**
     * GỬI BINARY DATA (upload file, image, etc.)
     */
    public static Map<String, Object> callMethodWithBinary(
            String serviceName,
            String methodName,
            byte[] binaryData,
            ManagedChannel channel) {
        
        GenericRequest request = GenericRequest.newBuilder()
            .setServiceName(serviceName)
            .setMethodName(methodName)
            .setMetadata(RequestMetadata.newBuilder()
                .setRequestId(UUID.randomUUID().toString())
                .setTimestamp(Timestamp.newBuilder()
                    .setSeconds(Instant.now().getEpochSecond()))
                .build())
            .setBinaryData(ByteString.copyFrom(binaryData))
            .build();
        
        DispatcherServiceGrpc.DispatcherServiceBlockingStub stub = 
            DispatcherServiceGrpc.newBlockingStub(channel);
        GenericResponse response = stub.dispatch(request);
        
        return parseResponse(response);
    }
    
    /**
     * GỬI TEXT DATA (CSV, XML, plain text)
     */
    public static Map<String, Object> callMethodWithText(
            String serviceName,
            String methodName,
            String textData,
            ManagedChannel channel) {
        
        GenericRequest request = GenericRequest.newBuilder()
            .setServiceName(serviceName)
            .setMethodName(methodName)
            .setMetadata(RequestMetadata.newBuilder()
                .setRequestId(UUID.randomUUID().toString())
                .setTimestamp(Timestamp.newBuilder()
                    .setSeconds(Instant.now().getEpochSecond()))
                .build())
            .setTextData(textData)
            .build();
        
        DispatcherServiceGrpc.DispatcherServiceBlockingStub stub = 
            DispatcherServiceGrpc.newBlockingStub(channel);
        GenericResponse response = stub.dispatch(request);
        
        return parseResponse(response);
    }
    
    /**
     * GỬI MULTI-PART DATA (nhiều file + JSON)
     */
    public static Map<String, Object> callMethodWithParts(
            String serviceName,
            String methodName,
            Map<String, DataPartInput> parts,
            ManagedChannel channel) {
        
        GenericRequest.Builder requestBuilder = GenericRequest.newBuilder()
            .setServiceName(serviceName)
            .setMethodName(methodName)
            .setMetadata(RequestMetadata.newBuilder()
                .setRequestId(UUID.randomUUID().toString())
                .setTimestamp(Timestamp.newBuilder()
                    .setSeconds(Instant.now().getEpochSecond()))
                .build());
        
        // Add all parts
        for (Map.Entry<String, DataPartInput> entry : parts.entrySet()) {
            DataPart.Builder partBuilder = DataPart.newBuilder()
                .setName(entry.getKey())
                .setContentType(entry.getValue().contentType);
            
            // Add metadata
            if (entry.getValue().metadata != null) {
                partBuilder.putAllMetadata(entry.getValue().metadata);
            }
            
            // Set data based on type
            if (entry.getValue().binaryData != null) {
                partBuilder.setBinary(ByteString.copyFrom(entry.getValue().binaryData));
            } else if (entry.getValue().jsonData != null) {
                Struct.Builder structBuilder = Struct.newBuilder();
                fillStruct(structBuilder, entry.getValue().jsonData);
                partBuilder.setJson(structBuilder.build());
            } else if (entry.getValue().textData != null) {
                partBuilder.setText(entry.getValue().textData);
            }
            
            requestBuilder.addParts(partBuilder.build());
        }
        
        DispatcherServiceGrpc.DispatcherServiceBlockingStub stub = 
            DispatcherServiceGrpc.newBlockingStub(channel);
        GenericResponse response = stub.dispatch(requestBuilder.build());
        
        return parseResponse(response);
    }
    
    /**
     * PARSE RESPONSE - Tự động detect response type
     */
    private static Map<String, Object> parseResponse(GenericResponse response) {
        Map<String, Object> result = new HashMap<>();
        
        // Parse status
        Map<String, Object> status = new HashMap<>();
        status.put("code", response.getStatus().getCode().name());
        status.put("message", response.getStatus().getMessage());
        
        if (response.getStatus().getErrorsCount() > 0) {
            List<Map<String, Object>> errors = new ArrayList<>();
            for (ErrorDetail error : response.getStatus().getErrorsList()) {
                Map<String, Object> errorMap = new HashMap<>();
                errorMap.put("field", error.getField());
                errorMap.put("code", error.getCode());
                errorMap.put("message", error.getMessage());
                errorMap.put("metadata", error.getMetadataMap());
                errors.add(errorMap);
            }
            status.put("errors", errors);
        }
        result.put("status", status);
        
        // Parse metadata
        Map<String, Object> metadata = new HashMap<>();
        metadata.put("request_id", response.getMetadata().getRequestId());
        metadata.put("processing_time_ms", response.getMetadata().getProcessingTimeMs());
        metadata.put("server_version", response.getMetadata().getServerVersion());
        metadata.put("headers", response.getMetadata().getHeadersMap());
        result.put("metadata", metadata);
        
        // Parse payload based on type
        String payloadType = response.getPayloadCase().name();
        
        if ("JSON_DATA".equals(payloadType)) {
            result.put("data", structToMap(response.getJsonData()));
        } else if ("BINARY_DATA".equals(payloadType)) {
            result.put("binary_data", response.getBinaryData().toByteArray());
        } else if ("TEXT_DATA".equals(payloadType)) {
            result.put("text_data", response.getTextData());
        }
        
        // Parse pagination if available
        if (response.hasPagination()) {
            Map<String, Object> pagination = new HashMap<>();
            pagination.put("page", response.getPagination().getPage());
            pagination.put("page_size", response.getPagination().getPageSize());
            pagination.put("total_items", response.getPagination().getTotalItems());
            pagination.put("total_pages", response.getPagination().getTotalPages());
            pagination.put("has_next", response.getPagination().getHasNext());
            pagination.put("has_previous", response.getPagination().getHasPrevious());
            result.put("pagination", pagination);
        }
        
        return result;
    }
    
    // ===== Helper Methods =====
    
    private static void fillStruct(Struct.Builder builder, Map<String, Object> map) {
        for (Map.Entry<String, Object> entry : map.entrySet()) {
            builder.putFields(entry.getKey(), toValue(entry.getValue()));
        }
    }
    
    private static Value toValue(Object obj) {
        if (obj == null) {
            return Value.newBuilder().setNullValue(0).build();
        } else if (obj instanceof String) {
            return Value.newBuilder().setStringValue((String) obj).build();
        } else if (obj instanceof Number) {
            return Value.newBuilder()
                .setNumberValue(((Number) obj).doubleValue()).build();
        } else if (obj instanceof Boolean) {
            return Value.newBuilder().setBoolValue((Boolean) obj).build();
        } else if (obj instanceof Map) {
            Struct.Builder structBuilder = Struct.newBuilder();
            fillStruct(structBuilder, (Map<String, Object>) obj);
            return Value.newBuilder().setStructValue(structBuilder).build();
        } else if (obj instanceof Iterable) {
            com.google.protobuf.ListValue.Builder listBuilder = 
                com.google.protobuf.ListValue.newBuilder();
            for (Object item : (Iterable<?>) obj) {
                listBuilder.addValues(toValue(item));
            }
            return Value.newBuilder().setListValue(listBuilder).build();
        }
        return Value.newBuilder().setNullValue(0).build();
    }
    
    private static Map<String, Object> structToMap(Struct struct) {
        Map<String, Object> result = new HashMap<>();
        struct.getFieldsMap().forEach((key, value) -> {
            result.put(key, valueToObject(value));
        });
        return result;
    }
    
    private static Object valueToObject(Value value) {
        switch (value.getKindCase()) {
            case NULL_VALUE:
                return null;
            case NUMBER_VALUE:
                return value.getNumberValue();
            case STRING_VALUE:
                return value.getStringValue();
            case BOOL_VALUE:
                return value.getBoolValue();
            case STRUCT_VALUE:
                return structToMap(value.getStructValue());
            case LIST_VALUE:
                return value.getListValue().getValuesList()
                    .stream()
                    .map(DynamicServiceProxy::valueToObject)
                    .collect(java.util.stream.Collectors.toList());
            default:
                return null;
        }
    }
    
    /**
     * Helper class để build multi-part request
     */
    public static class DataPartInput {
        public String contentType;
        public byte[] binaryData;
        public Map<String, Object> jsonData;
        public String textData;
        public Map<String, String> metadata;
        
        public static DataPartInput binary(byte[] data, String contentType, String filename) {
            DataPartInput part = new DataPartInput();
            part.binaryData = data;
            part.contentType = contentType;
            part.metadata = new HashMap<>();
            part.metadata.put("filename", filename);
            return part;
        }
        
        public static DataPartInput json(Map<String, Object> data) {
            DataPartInput part = new DataPartInput();
            part.jsonData = data;
            part.contentType = "application/json";
            return part;
        }
        
        public static DataPartInput text(String data, String contentType) {
            DataPartInput part = new DataPartInput();
            part.textData = data;
            part.contentType = contentType;
            return part;
        }
    }
}
```

### 3.3 Service Interface Definitions

**File**: `UserServiceInterface.java`

```java
package com.yourcompany.grpc.services;

public interface UserServiceInterface {
    UserResponse getUserById(UserRequest request);
    CreateUserResponse createUser(CreateUserRequest request);
    ListUsersResponse listUsers(ListUsersRequest request);
}

// Request/Response POJOs
class UserRequest {
    private int id;
    // getters/setters
}

class UserResponse {
    private int userId;
    private String name;
    private String email;
    // getters/setters
}
```

### 3.4 Client Usage Examples - Đầy đủ các loại dữ liệu

**File**: `MainClient.java`

```java
package com.yourcompany.grpc;

import com.yourcompany.grpc.client.IntrospectionClient;
import com.yourcompany.grpc.proxy.DynamicServiceProxy;
import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;

import java.io.File;
import java.nio.file.Files;
import java.util.*;

public class MainClient {
    public static void main(String[] args) throws Exception {
        // 1. Kết nối tới server
        ManagedChannel channel = ManagedChannelBuilder
            .forAddress("localhost", 50051)
            .usePlaintext()
            .build();
        
        System.out.println("=" .repeat(70));
        System.out.println("🚀 DYNAMIC GRPC CLIENT - MULTI-TYPE DATA SUPPORT");
        System.out.println("=" .repeat(70));
        
        // 2. Discovery services
        discoverServices(channel);
        
        // 3. Test các loại request khác nhau
        System.out.println("\n" + "=" .repeat(70));
        System.out.println("📊 TESTING DIFFERENT DATA TYPES");
        System.out.println("=" .repeat(70));
        
        testJsonRequest(channel);
        testPaginatedRequest(channel);
        testValidationError(channel);
        testBinaryUpload(channel);
        testBinaryDownload(channel);
        testTextExport(channel);
        testMultiPartUpload(channel);
        
        // 4. Cleanup
        channel.shutdown();
        System.out.println("\n✅ All tests completed!");
    }
    
    // ===== EXAMPLE 1: JSON Request/Response =====
    private static void testJsonRequest(ManagedChannel channel) {
        System.out.println("\n--- Example 1: JSON Request ---");
        
        Map<String, Object> request = Map.of("id", 1);
        Map<String, Object> response = DynamicServiceProxy.callMethod(
            "UserService",
            "get_user_by_id",
            request,
            channel
        );
        
        printResponse("Get User by ID", response);
    }
    
    // ===== EXAMPLE 2: Paginated Response =====
    private static void testPaginatedRequest(ManagedChannel channel) {
        System.out.println("\n--- Example 2: Paginated Request ---");
        
        Map<String, Object> request = Map.of(
            "page", 1,
            "page_size", 10,
            "search", "ali"
        );
        
        Map<String, Object> response = DynamicServiceProxy.callMethod(
            "UserService",
            "list_users",
            request,
            channel
        );
        
        printResponse("List Users (Paginated)", response);
        
        // Show pagination info
        if (response.containsKey("pagination")) {
            Map<String, Object> pagination = (Map) response.get("pagination");
            System.out.println("   📄 Pagination:");
            System.out.println("      Page: " + pagination.get("page"));
            System.out.println("      Total items: " + pagination.get("total_items"));
            System.out.println("      Has next: " + pagination.get("has_next"));
        }
    }
    
    // ===== EXAMPLE 3: Validation Error =====
    private static void testValidationError(ManagedChannel channel) {
        System.out.println("\n--- Example 3: Validation Error ---");
        
        // Missing required field
        Map<String, Object> request = Map.of("name", "John");
        
        Map<String, Object> response = DynamicServiceProxy.callMethod(
            "UserService",
            "create_user",
            request,
            channel
        );
        
        printResponse("Create User (Validation Error)", response);
        
        // Show validation errors
        Map<String, Object> status = (Map) response.get("status");
        if ("VALIDATION_ERROR".equals(status.get("code"))) {
            List<Map<String, Object>> errors = (List) status.get("errors");
            System.out.println("   ❌ Validation Errors:");
            for (Map<String, Object> error : errors) {
                System.out.println("      - Field: " + error.get("field"));
                System.out.println("        Code: " + error.get("code"));
                System.out.println("        Message: " + error.get("message"));
            }
        }
    }
    
    // ===== EXAMPLE 4: Upload Binary Data (File/Image) =====
    private static void testBinaryUpload(ManagedChannel channel) throws Exception {
        System.out.println("\n--- Example 4: Binary Upload (Avatar) ---");
        
        // Giả lập upload avatar
        byte[] fakeImageData = "fake_image_binary_content".getBytes();
        
        // Build multi-part request
        Map<String, DynamicServiceProxy.DataPartInput> parts = new HashMap<>();
        
        // Part 1: JSON data (user_id)
        parts.put("user_id", DynamicServiceProxy.DataPartInput.json(
            Map.of("user_id", 1)
        ));
        
        // Part 2: Binary data (avatar image)
        parts.put("avatar", DynamicServiceProxy.DataPartInput.binary(
            fakeImageData,
            "image/jpeg",
            "avatar.jpg"
        ));
        
        Map<String, Object> response = DynamicServiceProxy.callMethodWithParts(
            "UserService",
            "upload_avatar",
            parts,
            channel
        );
        
        printResponse("Upload Avatar", response);
        
        // Show uploaded file info
        Map<String, Object> data = (Map) response.get("data");
        if (data != null) {
            System.out.println("   📁 Uploaded File:");
            System.out.println("      URL: " + data.get("avatar_url"));
            System.out.println("      Size: " + data.get("file_size") + " bytes");
            System.out.println("      Type: " + data.get("content_type"));
        }
    }
    
    // ===== EXAMPLE 5: Download Binary Data =====
    private static void testBinaryDownload(ManagedChannel channel) {
        System.out.println("\n--- Example 5: Binary Download (Avatar) ---");
        
        Map<String, Object> request = Map.of("user_id", 1);
        
        Map<String, Object> response = DynamicServiceProxy.callMethod(
            "UserService",
            "download_avatar",
            request,
            channel
        );
        
        // Check if response contains binary data
        if (response.containsKey("binary_data")) {
            byte[] binaryData = (byte[]) response.get("binary_data");
            Map<String, Object> metadata = (Map) response.get("metadata");
            Map<String, String> headers = (Map) metadata.get("headers");
            
            System.out.println("   ✅ Binary Data Received:");
            System.out.println("      Size: " + binaryData.length + " bytes");
            System.out.println("      Content-Type: " + headers.get("content_type"));
            System.out.println("      Filename: " + headers.get("filename"));
            
            // Save to file (optional)
            // Files.write(new File("downloaded_avatar.jpg").toPath(), binaryData);
        }
    }
    
    // ===== EXAMPLE 6: Text Export (CSV) =====
    private static void testTextExport(ManagedChannel channel) {
        System.out.println("\n--- Example 6: Text Export (CSV) ---");
        
        Map<String, Object> response = DynamicServiceProxy.callMethod(
            "UserService",
            "export_users_csv",
            Map.of(),
            channel
        );
        
        // Check if response contains text data
        if (response.containsKey("text_data")) {
            String csvContent = (String) response.get("text_data");
            Map<String, Object> metadata = (Map) response.get("metadata");
            Map<String, String> headers = (Map) metadata.get("headers");
            
            System.out.println("   ✅ CSV Data Received:");
            System.out.println("      Filename: " + headers.get("filename"));
            System.out.println("      Size: " + headers.get("size") + " bytes");
            System.out.println("      Content Preview:");
            
            // Show first 3 lines
            String[] lines = csvContent.split("\n");
            for (int i = 0; i < Math.min(3, lines.length); i++) {
                System.out.println("         " + lines[i]);
            }
            if (lines.length > 3) {
                System.out.println("         ... (" + (lines.length - 3) + " more lines)");
            }
        }
    }
    
    // ===== EXAMPLE 7: Multi-Part Upload (File + JSON metadata) =====
    private static void testMultiPartUpload(ManagedChannel channel) throws Exception {
        System.out.println("\n--- Example 7: Multi-Part Upload ---");
        
        // Upload profile: avatar + bio + preferences
        Map<String, DynamicServiceProxy.DataPartInput> parts = new HashMap<>();
        
        // Part 1: Avatar image
        parts.put("avatar", DynamicServiceProxy.DataPartInput.binary(
            "fake_avatar_data".getBytes(),
            "image/jpeg",
            "avatar.jpg"
        ));
        
        // Part 2: Cover image
        parts.put("cover", DynamicServiceProxy.DataPartInput.binary(
            "fake_cover_data".getBytes(),
            "image/png",
            "cover.png"
        ));
        
        // Part 3: Bio (JSON)
        parts.put("bio", DynamicServiceProxy.DataPartInput.json(
            Map.of(
                "text", "Software Engineer at ABC Corp",
                "location", "San Francisco",
                "website", "https://example.com"
            )
        ));
        
        // Part 4: Preferences (JSON)
        parts.put("preferences", DynamicServiceProxy.DataPartInput.json(
            Map.of(
                "theme", "dark",
                "language", "en",
                "notifications", true
            )
        ));
        
        System.out.println("   📦 Uploading 4 parts: avatar, cover, bio, preferences");
        System.out.println("   (This example shows capability - implement server method to test)");
    }
    
    // ===== Helper: Discover Services =====
    private static void discoverServices(ManagedChannel channel) {
        IntrospectionClient introspection = new IntrospectionClient("localhost", 50051);
        Map<String, List<String>> services = introspection.discoverServices();
        
        System.out.println("\n📋 DISCOVERED SERVICES:");
        services.forEach((serviceName, methods) -> {
            System.out.println("   📦 " + serviceName + ":");
            methods.forEach(m -> System.out.println("      ✓ " + m));
        });
        
        introspection.shutdown();
    }
    
    // ===== Helper: Print Response =====
    private static void printResponse(String title, Map<String, Object> response) {
        System.out.println("\n   📬 Response: " + title);
        
        // Print status
        Map<String, Object> status = (Map) response.get("status");
        String statusIcon = "SUCCESS".equals(status.get("code")) ? "✅" : "❌";
        System.out.println("      " + statusIcon + " Status: " + status.get("code"));
        System.out.println("         Message: " + status.get("message"));
        
        // Print data if available
        if (response.containsKey("data") && response.get("data") != null) {
            Map<String, Object> data = (Map) response.get("data");
            System.out.println("      📊 Data:");
            data.forEach((key, value) -> {
                System.out.println("         " + key + ": " + value);
            });
        }
        
        // Print metadata
        Map<String, Object> metadata = (Map) response.get("metadata");
        System.out.println("      ⏱️  Processing time: " + 
            metadata.get("processing_time_ms") + "ms");
    }
}
```

**Output mẫu**:

```
======================================================================
🚀 DYNAMIC GRPC CLIENT - MULTI-TYPE DATA SUPPORT
======================================================================

📋 DISCOVERED SERVICES:
   📦 UserService:
      ✓ get_user_by_id
      ✓ create_user
      ✓ list_users
      ✓ upload_avatar
      ✓ download_avatar
      ✓ export_users_csv

======================================================================
📊 TESTING DIFFERENT DATA TYPES
======================================================================

--- Example 1: JSON Request ---

   📬 Response: Get User by ID
      ✅ Status: SUCCESS
         Message: User found successfully
      📊 Data:
         user_id: 1
         name: Alice
         email: alice@example.com
         avatar_url: https://example.com/avatar/alice.jpg
         created_at: 2024-01-15T10:30:00Z
      ⏱️  Processing time: 15ms

--- Example 2: Paginated Request ---

   📬 Response: List Users (Paginated)
      ✅ Status: SUCCESS
         Message: Success
      📊 Data:
         items: [{id=1, name=Alice, email=alice@example.com}]
      📄 Pagination:
         Page: 1
         Total items: 1
         Has next: false
      ⏱️  Processing time: 8ms

--- Example 3: Validation Error ---

   📬 Response: Create User (Validation Error)
      ❌ Status: VALIDATION_ERROR
         Message: Validation failed
      ❌ Validation Errors:
         - Field: email
           Code: REQUIRED
           Message: Field 'email' is required
      ⏱️  Processing time: 3ms

--- Example 4: Binary Upload (Avatar) ---

   📬 Response: Upload Avatar
      ✅ Status: SUCCESS
         Message: Avatar uploaded successfully
      📁 Uploaded File:
         URL: https://example.com/uploads/avatars/user_1_avatar.jpg
         Size: 25 bytes
         Type: image/jpeg
      ⏱️  Processing time: 45ms

--- Example 5: Binary Download (Avatar) ---

   ✅ Binary Data Received:
      Size: 26 bytes
      Content-Type: image/jpeg
      Filename: user_1_avatar.jpg

--- Example 6: Text Export (CSV) ---

   ✅ CSV Data Received:
      Filename: users_export.csv
      Size: 85 bytes
      Content Preview:
         id,name,email
         1,Alice,alice@example.com
         2,Bob,bob@example.com
         ... (0 more lines)

--- Example 7: Multi-Part Upload ---

   📦 Uploading 4 parts: avatar, cover, bio, preferences
   (This example shows capability - implement server method to test)

✅ All tests completed!
```

---

## 🔑 Tóm Tắt Kỹ Thuật

| Thành phần | Công nghệ/Khái niệm | Mục đích |
|------------|---------------------|----------|
| **Python Server** | Introspection (`inspect`), Reflection (`getattr`) | Tự động đọc service và method để xử lý Introspection và Dispatch |
| **Data Format** | Protobuf `Struct` | Thay thế kiểu dữ liệu mạnh bằng cấu trúc key-value linh hoạt (như JSON) |
| **Java Client** | Dynamic Proxy (Java Reflection) | Tự động tạo proxy dựa trên metadata, che giấu Dispatcher bên dưới |
| **Registration** | Decorator Pattern (`@grpc_service`) | Tự động đăng ký service vào registry |
| **Routing** | Dictionary Lookup + `getattr()` | Ánh xạ request tới method thực tế |

---

## 📂 Cấu Trúc Thư Mục Hoàn Chỉnh

```
project-root/
├── protos/
│   ├── generic_data.proto           # Static: GenericRequest/Response
│   └── introspection.proto          # Static: ServiceIntrospection
│
├── python-server/
│   ├── services/                    # ← CHỈ CHỈNH SỬA Ở ĐÂY!
│   │   ├── __init__.py
│   │   ├── user_service.py         # @grpc_service
│   │   ├── product_service.py      # @grpc_service
│   │   ├── order_service.py        # @grpc_service
│   │   └── payment_service.py      # @grpc_service (NEW!)
│   │
│   ├── generated/                   # Auto-generated, đừng sửa
│   │   ├── generic_data_pb2.py
│   │   ├── generic_data_pb2_grpc.py
│   │   ├── introspection_pb2.py
│   │   └── introspection_pb2_grpc.py
│   │
│   ├── service_registry.py         # Auto-discovery logic
│   ├── dispatcher.py               # GenericRequest router
│   ├── introspector.py             # Metadata provider
│   ├── grpc_server.py              # Main server (auto-import)
│   ├── requirements.txt
│   └── README.md
│
└── java-client/
    ├── src/main/
    │   ├── java/com/yourcompany/grpc/
    │   │   ├── client/
    │   │   │   └── IntrospectionClient.java    # Service discovery
    │   │   │
    │   │   ├── proxy/
    │   │   │   └── DynamicServiceProxy.java    # Dynamic invocation
    │   │   │
    │   │   ├── services/                       # Optional interfaces
    │   │   │   └── UserServiceInterface.java   # Type-safe (nếu muốn)
    │   │   │
    │   │   └── MainClient.java                 # Entry point
    │   │
    │   └── proto/                   # Symlink tới ../../../protos/
    │       ├── generic_data.proto
    │       └── introspection.proto
    │
    ├── build/generated/             # Auto-generated Java stubs
    │   └── source/proto/main/java/
    │       └── grpc/dynamic/
    │           ├── GenericData.java
    │           ├── DispatcherServiceGrpc.java
    │           ├── Introspection.java
    │           └── ServiceIntrospectionGrpc.java
    │
    ├── build.gradle                 # Protobuf plugin config
    └── README.md
```

### 📝 Quy Tắc Quan Trọng

**✅ Được phép sửa:**
- `python-server/services/*.py` - Tất cả business logic
- `java-client/src/main/java/**/*.java` - Client application code

**❌ KHÔNG được sửa:**
- `generated/` hoặc `build/generated/` - Auto-generated code
- `protos/*.proto` - Chỉ sửa khi thay đổi base protocol
- `service_registry.py`, `dispatcher.py`, `introspector.py` - Core framework

**🔄 Khi nào cần rebuild?**
- Python: Chỉ khi thay đổi `.proto` file → Re-run protoc
- Java: Chỉ khi thay đổi `.proto` file → Gradle sẽ tự rebuild
- Thêm service mới: KHÔNG CẦN rebuild gì cả!

---

## 🚀 Hướng Dẫn Triển Khai

### Bước 1: Compile Protocol Buffers

**Python:**
```bash
cd python-server
python -m grpc_tools.protoc \
    -I../protos \
    --python_out=./generated \
    --grpc_python_out=./generated \
    ../protos/*.proto
```

**Java (Gradle):**
```groovy
// build.gradle
plugins {
    id 'com.google.protobuf' version '0.9.4'
}

protobuf {
    protoc {
        artifact = 'com.google.protobuf:protoc:3.24.0'
    }
    plugins {
        grpc {
            artifact = 'io.grpc:protoc-gen-grpc-java:1.58.0'
        }
    }
    generateProtoTasks {
        all()*.plugins {
            grpc {}
        }
    }
}
```

### Bước 2: Chạy Python Server

```bash
cd python-server
pip install -r requirements.txt
python grpc_server.py
```

### Bước 3: Chạy Java Client

```bash
cd java-client
./gradlew run
```

---

## 🎯 Workflow Hoàn Toàn Tự Động

### 🔄 Khi Thêm Service Mới

**Trên Python Server:**
```bash
# Bước 1: Tạo file service mới
$ cd python-server/services/
$ touch payment_service.py
```

```python
# Bước 2: Code service (CHỈ CẦN DECORATOR!)
from service_registry import grpc_service

@grpc_service  # ← Dòng duy nhất cần thêm!
class PaymentService:
    def process_payment(self, request_data: dict) -> dict:
        amount = request_data.get("amount")
        return {"transaction_id": "TXN123", "status": "success"}
```

```bash
# Bước 3: Restart server
$ python grpc_server.py

# Output:
🔍 Auto-discovering services in 'services' package...
   📦 Importing: services.user_service
✅ Registered service: UserService
   📦 Importing: services.product_service
✅ Registered service: ProductService
   📦 Importing: services.order_service
✅ Registered service: OrderService
   📦 Importing: services.payment_service  ← MỚI!
✅ Registered service: PaymentService      ← MỚI!
============================================================

🚀 gRPC Server started on port 50051
📋 Registered 4 service(s):
   ✓ UserService
   ✓ ProductService
   ✓ OrderService
   ✓ PaymentService  ← TỰ ĐỘNG XUẤT HIỆN!
```

**Trên Java Client:**
```bash
# KHÔNG CẦN LÀM GÌ! Chỉ cần chạy lại client:
$ ./gradlew run

# Output:
============================================================
🔍 AUTO-DISCOVERED SERVICES FROM SERVER:
============================================================
📦 UserService:
   ✓ get_user_by_id
   ✓ create_user
📦 ProductService:
   ✓ get_product
   ✓ search_products
📦 OrderService:
   ✓ create_order
   ✓ get_order_status
📦 PaymentService:  ← TỰ ĐỘNG PHÁT HIỆN!
   ✓ process_payment
============================================================

✅ Created proxy for: UserService
✅ Created proxy for: ProductService
✅ Created proxy for: OrderService
✅ Created proxy for: PaymentService  ← SẴN SÀNG SỬ DỤNG!
```

```java
// Gọi service mới NGAY LẬP TỨC:
Map<String, Object> paymentRequest = Map.of(
    "amount", 99.99,
    "currency", "USD",
    "card_number", "4111111111111111"
);

Map<String, Object> result = DynamicServiceProxy.callMethod(
    "PaymentService",
    "process_payment",
    paymentRequest,
    channel
);

System.out.println("💳 Payment: " + result.get("transaction_id"));
// Output: 💳 Payment: TXN123
```

---

## 🎯 So Sánh: Trước và Sau

### ❌ Cách Truyền Thống (Static Stub)

```
Developer thêm service mới trên Python:
  ↓
Sửa .proto file
  ↓
Compile .proto → Generate stubs
  ↓
Gửi .proto file cho Java team
  ↓
Java team compile → Generate Java stubs
  ↓
Java team update code để import stub mới
  ↓
Rebuild Java project
  ↓
Deploy cả 2 bên
  ↓
⏱️ Tổng thời gian: 30-60 phút
```

### ✅ Với Dynamic gRPC Introspection

```
Developer thêm service mới trên Python:
  ↓
Tạo file services/new_service.py với @grpc_service
  ↓
Restart Python server
  ↓
Java client tự động phát hiện service mới
  ↓
⏱️ Tổng thời gian: 30 giây!
```

---

## 🎯 Lợi Ích & Use Cases

### ✅ Lợi Ích
1. **Không cần recompile stub**: Thêm service mới trên server → Client tự động khám phá
2. **Flexibility**: Dễ dàng mở rộng và thay đổi
3. **Rapid Development**: Dev backend không cần đợi frontend update stub
4. **Microservices**: Phù hợp cho hệ thống nhiều service động
5. **Multi-type Support**: Hỗ trợ đầy đủ JSON, Binary, Text, Multi-part data
6. **Standardized Protocol**: Cấu trúc request/response chuẩn hóa với status codes, validation errors, metadata

### 🎯 Use Cases
- **Plugin Architecture**: Các service có thể được thêm/bớt động
- **Multi-tenant Systems**: Mỗi tenant có các service khác nhau
- **Rapid Prototyping**: Thử nghiệm API nhanh
- **Admin Tools**: Tool quản trị cần gọi nhiều service khác nhau
- **File Management**: Upload/download files, images, documents
- **Data Export**: Export CSV, JSON, XML, PDF
- **IoT Systems**: Xử lý binary data từ sensors

---

## 📊 Các Loại Dữ Liệu Được Hỗ Trợ

### 1. JSON Data (Mặc định)
**Use case**: API REST-like, CRUD operations, queries

**Python:**
```python
def get_user(self, request_data: dict) -> dict:
    return self.response.success({
        "user_id": 1,
        "name": "Alice",
        "email": "alice@example.com"
    })
```

**Java:**
```java
Map<String, Object> request = Map.of("id", 1);
Map<String, Object> response = DynamicServiceProxy.callMethod(
    "UserService", "get_user", request, channel
);
```

---

### 2. Binary Data (Files, Images, Documents)
**Use case**: Upload avatar, download PDF, image processing

**Python:**
```python
def upload_avatar(self, request_data: dict) -> dict:
    avatar = request_data["avatar"]
    binary_data = base64.b64decode(avatar["binary"])
    
    # Save file
    with open(f"/uploads/{filename}", "wb") as f:
        f.write(binary_data)
    
    return self.response.success({
        "url": f"/uploads/{filename}",
        "size": len(binary_data)
    })
```

**Java:**
```java
// Upload
byte[] imageData = Files.readAllBytes(Paths.get("avatar.jpg"));
Map<String, DataPartInput> parts = Map.of(
    "avatar", DataPartInput.binary(imageData, "image/jpeg", "avatar.jpg")
);
DynamicServiceProxy.callMethodWithParts("UserService", "upload_avatar", parts, channel);

// Download
Map<String, Object> response = DynamicServiceProxy.callMethod(
    "UserService", "download_avatar", Map.of("user_id", 1), channel
);
byte[] imageData = (byte[]) response.get("binary_data");
Files.write(Paths.get("downloaded.jpg"), imageData);
```

---

### 3. Text Data (CSV, XML, Logs)
**Use case**: Export data, logs, plain text content

**Python:**
```python
def export_users_csv(self, request_data: dict) -> dict:
    csv_content = "id,name,email\n"
    csv_content += "1,Alice,alice@example.com\n"
    
    return {
        "status": {"code": "SUCCESS", "message": "Exported"},
        "text_data": csv_content,
        "metadata": {
            "content_type": "text/csv",
            "filename": "users.csv"
        }
    }
```

**Java:**
```java
Map<String, Object> response = DynamicServiceProxy.callMethod(
    "UserService", "export_users_csv", Map.of(), channel
);
String csvContent = (String) response.get("text_data");
Files.writeString(Paths.get("users.csv"), csvContent);
```

---

### 4. Multi-Part Data (Mixed content)
**Use case**: Upload form với file + metadata, batch operations

**Python:**
```python
def update_profile(self, request_data: dict) -> dict:
    # request_data có nhiều parts
    user_id = request_data["user_info"]["user_id"]
    avatar = request_data.get("avatar")  # Binary part
    bio = request_data.get("bio")        # JSON part
    
    # Process each part...
    return self.response.success({
        "updated": True,
        "fields": ["avatar", "bio"]
    })
```

**Java:**
```java
Map<String, DataPartInput> parts = new HashMap<>();
parts.put("user_info", DataPartInput.json(Map.of("user_id", 1)));
parts.put("avatar", DataPartInput.binary(avatarBytes, "image/jpeg", "avatar.jpg"));
parts.put("bio", DataPartInput.json(Map.of("text", "Engineer", "location", "SF")));

DynamicServiceProxy.callMethodWithParts("UserService", "update_profile", parts, channel);
```

---

### 5. Pagination
**Use case**: List operations, search results

**Python:**
```python
def list_users(self, request_data: dict) -> dict:
    page = request_data.get("page", 1)
    page_size = request_data.get("page_size", 10)
    
    # Query database with pagination
    users = db.query_users(page, page_size)
    total = db.count_users()
    
    return self.response.paginated(
        items=users,
        page=page,
        page_size=page_size,
        total=total
    )
```

**Java:**
```java
Map<String, Object> response = DynamicServiceProxy.callMethod(
    "UserService", 
    "list_users", 
    Map.of("page", 1, "page_size", 20), 
    channel
);

Map<String, Object> pagination = (Map) response.get("pagination");
System.out.println("Total: " + pagination.get("total_items"));
System.out.println("Has next: " + pagination.get("has_next"));
```

---

### 6. Validation Errors
**Use case**: Form validation, input checking

**Python:**
```python
def create_user(self, request_data: dict) -> dict:
    errors = []
    
    if not request_data.get("email"):
        errors.append({
            "field": "email",
            "code": "REQUIRED",
            "message": "Email is required"
        })
    
    if not request_data.get("name"):
        errors.append({
            "field": "name",
            "code": "REQUIRED",
            "message": "Name is required"
        })
    
    if errors:
        return self.response.validation_error(errors)
    
    # Create user...
    return self.response.success({"user_id": 123})
```

**Java:**
```java
Map<String, Object> response = DynamicServiceProxy.callMethod(
    "UserService", 
    "create_user", 
    Map.of("name", "John"), // Missing email
    channel
);

Map<String, Object> status = (Map) response.get("status");
if ("VALIDATION_ERROR".equals(status.get("code"))) {
    List<Map<String, Object>> errors = (List) status.get("errors");
    for (Map<String, Object> error : errors) {
        System.err.println(error.get("field") + ": " + error.get("message"));
    }
}
```

---

## 📋 Status Codes Chuẩn

| Code | Ý nghĩa | Use case |
|------|---------|----------|
| `SUCCESS` | Thành công | Normal operation |
| `PARTIAL_SUCCESS` | Một phần thành công | Batch operations |
| `ERROR` | Lỗi chung | Generic error |
| `VALIDATION_ERROR` | Lỗi validation | Invalid input |
| `NOT_FOUND` | Không tìm thấy | Resource not found |
| `UNAUTHORIZED` | Chưa xác thực | Authentication failed |
| `FORBIDDEN` | Không có quyền | Authorization failed |
| `TIMEOUT` | Timeout | Operation timeout |
| `INTERNAL_ERROR` | Lỗi server | Server error |

---

## 🔒 Best Practices cho Data Handling

### 1. Luôn validate input
```python
def create_user(self, request_data: dict) -> dict:
    # Validate required fields
    errors = self.validate_required_fields(request_data, ["name", "email"])
    if errors:
        return self.response.validation_error(errors)
    
    # Validate format
    if not self._is_valid_email(request_data["email"]):
        return self.response.validation_error([{
            "field": "email",
            "code": "INVALID_FORMAT",
            "message": "Invalid email format"
        }])
```

### 2. Giới hạn kích thước file
```python
def upload_file(self, request_data: dict) -> dict:
    file_data = request_data["file"]
    size = len(base64.b64decode(file_data["binary"]))
    
    MAX_SIZE = 10 * 1024 * 1024  # 10MB
    if size > MAX_SIZE:
        return self.response.error(
            "File too large. Maximum size is 10MB",
            "FILE_TOO_LARGE"
        )
```

### 3. Sử dụng content-type đúng
```python
def download_file(self, request_data: dict) -> dict:
    file_path = request_data["file_path"]
    
    # Detect content type
    if file_path.endswith(".pdf"):
        content_type = "application/pdf"
    elif file_path.endswith(".jpg") or file_path.endswith(".jpeg"):
        content_type = "image/jpeg"
    # ... other types
    
    return {
        "status": {"code": "SUCCESS"},
        "binary_data": base64.b64encode(file_bytes).decode(),
        "metadata": {
            "content_type": content_type,
            "filename": os.path.basename(file_path)
        }
    }
```

### 4. Handle encoding properly
```python
# Python
binary_data = base64.b64encode(file_bytes).decode('utf-8')

# Java
String base64String = Base64.getEncoder().encodeToString(fileBytes);
byte[] fileBytes = Base64.getDecoder().decode(base64String);
```

### 5. Streaming cho file lớn
Với file rất lớn, sử dụng streaming:
```python
def DispatchServerStream(self, request, context):
    """Stream large file in chunks"""
    chunk_size = 1024 * 1024  # 1MB chunks
    
    with open(file_path, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            
            yield GenericResponse(
                status=ResponseStatus(code="SUCCESS"),
                binary_data=chunk
            )
```

---
