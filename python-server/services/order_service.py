# services/order_service.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from service_registry import grpc_service
from services.base_service import BaseService
from typing import Dict, Any
from datetime import datetime

@grpc_service
class OrderService(BaseService):
    """Service quản lý đơn hàng - Tự động được phát hiện"""
    
    def create_order(self, request_data: Dict[str, Any]) -> Dict:
        """
        Tạo đơn hàng mới
        
        Input:
        {
            "user_id": 1,
            "items": [
                {"product_id": 1, "quantity": 2},
                {"product_id": 3, "quantity": 1}
            ]
        }
        """
        errors = self.validate_required_fields(request_data, ["user_id", "items"])
        if errors:
            return self.response.validation_error(errors)
        
        user_id = request_data["user_id"]
        items = request_data["items"]
        
        # Validate items
        if not items or len(items) == 0:
            return self.response.validation_error([{
                "field": "items",
                "code": "EMPTY_LIST",
                "message": "Order must contain at least one item"
            }])
        
        # Calculate total
        total = 0
        for item in items:
            # Giả lập giá sản phẩm
            price = 50.0  # Mock price
            quantity = item.get("quantity", 1)
            total += price * quantity
        
        # Giả lập tạo đơn hàng
        order = {
            "order_id": 12345,
            "user_id": user_id,
            "status": "created",
            "total": total,
            "items": items,
            "created_at": datetime.utcnow().isoformat() + "Z"
        }
        
        return self.response.success(
            data=order,
            message="Order created successfully"
        )
    
    def get_order_status(self, request_data: Dict[str, Any]) -> Dict:
        """
        Lấy trạng thái đơn hàng
        
        Input: {"order_id": 12345}
        """
        errors = self.validate_required_fields(request_data, ["order_id"])
        if errors:
            return self.response.validation_error(errors)
        
        order_id = request_data["order_id"]
        
        # Giả lập database
        orders_db = {
            12345: {
                "order_id": 12345,
                "status": "shipped",
                "tracking_number": "TRACK123456",
                "estimated_delivery": "2024-12-25"
            },
            12346: {
                "order_id": 12346,
                "status": "processing",
                "tracking_number": None,
                "estimated_delivery": "2024-12-28"
            }
        }
        
        if order_id in orders_db:
            return self.response.success(
                data=orders_db[order_id],
                message="Order found"
            )
        else:
            return self.response.not_found("Order", order_id)
    
    def cancel_order(self, request_data: Dict[str, Any]) -> Dict:
        """
        Hủy đơn hàng
        
        Input: {"order_id": 12345, "reason": "Changed mind"}
        """
        errors = self.validate_required_fields(request_data, ["order_id"])
        if errors:
            return self.response.validation_error(errors)
        
        order_id = request_data["order_id"]
        reason = request_data.get("reason", "No reason provided")
        
        # Giả lập hủy đơn
        return self.response.success(
            data={
                "order_id": order_id,
                "status": "cancelled",
                "reason": reason,
                "cancelled_at": datetime.utcnow().isoformat() + "Z"
            },
            message=f"Order {order_id} cancelled successfully"
        )
