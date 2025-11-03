# Python gRPC Server - Dynamic Service Introspection

## 🚀 Quick Start

### 1. Cài đặt Dependencies

```bash
pip install -r requirements.txt
```

### 2. Compile Protocol Buffers

```bash
python -m grpc_tools.protoc -I../protos --python_out=./generated --grpc_python_out=./generated ../protos/generic_data.proto ../protos/introspection.proto
```

### 3. Chạy Server

```bash
python grpc_server.py
```

Output:
```
============================================================
🔍 Auto-discovering services in 'services' package...
   📦 Importing: services.base_service
   📦 Importing: services.user_service
✅ Registered service: UserService
   📦 Importing: services.product_service
✅ Registered service: ProductService
   📦 Importing: services.order_service
✅ Registered service: OrderService
✨ Discovery complete! Found 3 service(s)
============================================================

🚀 gRPC Server started on port 50051
📋 Registered 3 service(s):
   ✓ UserService
   ✓ ProductService
   ✓ OrderService

💡 To add new service: Just create a new file in services/ with @grpc_service decorator
   Server will auto-discover it on next restart!
```

## 📁 Cấu Trúc Thư Mục

```
python-server/
├── services/                 # Business services (CHỈ CHỈNH ĐÂY!)
│   ├── __init__.py
│   ├── base_service.py       # Base class với utilities
│   ├── user_service.py       # User management service
│   ├── product_service.py    # Product management service
│   └── order_service.py      # Order management service
│
├── generated/                # Auto-generated (ĐỪNG SỬA!)
│   ├── generic_data_pb2.py
│   ├── generic_data_pb2_grpc.py
│   ├── introspection_pb2.py
│   └── introspection_pb2_grpc.py
│
├── service_registry.py       # Service auto-discovery
├── dispatcher.py             # Generic request dispatcher
├── introspector.py           # Service introspection
├── grpc_server.py            # Main server
└── requirements.txt          # Python dependencies
```

## ✨ Thêm Service Mới

### Bước 1: Tạo file mới trong `services/`

```bash
touch services/payment_service.py
```

### Bước 2: Viết code service

```python
# services/payment_service.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from service_registry import grpc_service
from services.base_service import BaseService
from typing import Dict, Any

@grpc_service  # ← Decorator tự động đăng ký service!
class PaymentService(BaseService):
    """Service xử lý thanh toán"""
    
    def process_payment(self, request_data: Dict[str, Any]) -> Dict:
        """
        Xử lý thanh toán
        
        Input: {"amount": 99.99, "currency": "USD", "card": "4111..."}
        """
        errors = self.validate_required_fields(request_data, ["amount", "currency"])
        if errors:
            return self.response.validation_error(errors)
        
        amount = request_data["amount"]
        currency = request_data["currency"]
        
        # Business logic here
        transaction_id = "TXN" + str(int(amount * 1000))
        
        return self.response.success(
            data={
                "transaction_id": transaction_id,
                "status": "success",
                "amount": amount,
                "currency": currency
            },
            message="Payment processed successfully"
        )
```

### Bước 3: Restart server

```bash
python grpc_server.py
```

**Không cần sửa code nào khác!** Service mới sẽ tự động được phát hiện và đăng ký.

## 📋 Response Format Chuẩn

### Success Response

```python
return self.response.success(
    data={"user_id": 1, "name": "Alice"},
    message="Operation successful"
)
```

```json
{
  "status": {
    "code": "SUCCESS",
    "message": "Operation successful"
  },
  "data": {
    "user_id": 1,
    "name": "Alice"
  }
}
```

### Validation Error

```python
return self.response.validation_error([
    {"field": "email", "code": "REQUIRED", "message": "Email is required"},
    {"field": "age", "code": "INVALID_VALUE", "message": "Age must be >= 18"}
])
```

```json
{
  "status": {
    "code": "VALIDATION_ERROR",
    "message": "Validation failed",
    "errors": [
      {"field": "email", "code": "REQUIRED", "message": "Email is required"},
      {"field": "age", "code": "INVALID_VALUE", "message": "Age must be >= 18"}
    ]
  },
  "data": null
}
```

### Not Found Response

```python
return self.response.not_found("User", user_id)
```

```json
{
  "status": {
    "code": "NOT_FOUND",
    "message": "User with identifier '999' not found"
  },
  "data": null
}
```

### Paginated Response

```python
return self.response.paginated(
    items=[{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}],
    page=1,
    page_size=10,
    total=50
)
```

```json
{
  "status": {"code": "SUCCESS", "message": "Success"},
  "data": {
    "items": [{"id": 1, "name": "Alice"}, {"id": 2, "name": "Bob"}]
  },
  "pagination": {
    "page": 1,
    "page_size": 10,
    "total_items": 50,
    "total_pages": 5,
    "has_next": true,
    "has_previous": false
  }
}
```

## 🔧 Development Tips

### 1. Sử dụng BaseService helpers

```python
from services.base_service import BaseService

class MyService(BaseService):
    def my_method(self, request_data: dict) -> dict:
        # Validate required fields
        errors = self.validate_required_fields(request_data, ["field1", "field2"])
        if errors:
            return self.response.validation_error(errors)
        
        # Business logic...
        return self.response.success(data={...})
```

### 2. Testing individual service

```python
# test_user_service.py
from services.user_service import UserService

service = UserService()
result = service.get_user_by_id({"id": 1})
print(result)
```

### 3. Logging

```python
import logging

logger = logging.getLogger(__name__)

@grpc_service
class MyService(BaseService):
    def my_method(self, request_data: dict) -> dict:
        logger.info(f"Processing request: {request_data}")
        # ...
```

## 🐛 Troubleshooting

### Problem: Service không được auto-discover

**Kiểm tra:**
1. File có trong `services/` không?
2. Có decorator `@grpc_service` chưa?
3. Có syntax error không?
4. Console output có hiện `Importing: services.your_service` không?

### Problem: Import error

**Giải pháp:** Thêm path setup vào đầu file service:

```python
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
```

### Problem: Module not found

**Kiểm tra:**
1. Đã chạy `pip install -r requirements.txt` chưa?
2. Đã compile protobuf chưa?
3. Thư mục `generated/` có file `*_pb2.py` chưa?

## 📚 More Information

- Protocol Buffers: https://protobuf.dev/
- gRPC Python: https://grpc.io/docs/languages/python/
- Python Type Hints: https://docs.python.org/3/library/typing.html
