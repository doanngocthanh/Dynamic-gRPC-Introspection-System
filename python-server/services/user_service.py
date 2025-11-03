# services/user_service.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from service_registry import grpc_service
from services.base_service import BaseService
import base64
from typing import Dict, Any
from datetime import datetime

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
        page = int(request_data.get("page", 1))
        page_size = int(request_data.get("page_size", 10))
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
