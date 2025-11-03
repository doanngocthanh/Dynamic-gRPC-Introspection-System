# services/product_service.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from service_registry import grpc_service
from services.base_service import BaseService
from typing import Dict, Any

@grpc_service
class ProductService(BaseService):
    """Service quản lý sản phẩm"""
    
    def get_product(self, request_data: Dict[str, Any]) -> Dict:
        """
        Lấy thông tin sản phẩm
        
        Input: {"id": 1}
        """
        errors = self.validate_required_fields(request_data, ["id"])
        if errors:
            return self.response.validation_error(errors)
        
        product_id = request_data.get("id")
        
        # Giả lập database
        products_db = {
            1: {"product_id": 1, "name": "Laptop", "price": 999.99, "stock": 50},
            2: {"product_id": 2, "name": "Mouse", "price": 29.99, "stock": 200},
            3: {"product_id": 3, "name": "Keyboard", "price": 79.99, "stock": 150}
        }
        
        if product_id in products_db:
            return self.response.success(
                data=products_db[product_id],
                message="Product found"
            )
        else:
            return self.response.not_found("Product", product_id)
    
    def search_products(self, request_data: Dict[str, Any]) -> Dict:
        """
        Tìm kiếm sản phẩm
        
        Input: {"query": "lap", "page": 1, "page_size": 10}
        """
        query = request_data.get("query", "").lower()
        page = request_data.get("page", 1)
        page_size = request_data.get("page_size", 10)
        
        # Giả lập database
        all_products = [
            {"id": 1, "name": "Laptop", "price": 999.99},
            {"id": 2, "name": "Mouse", "price": 29.99},
            {"id": 3, "name": "Keyboard", "price": 79.99},
            {"id": 4, "name": "Monitor", "price": 299.99},
            {"id": 5, "name": "Headphones", "price": 149.99}
        ]
        
        # Filter by query
        if query:
            filtered_products = [
                p for p in all_products 
                if query in p["name"].lower()
            ]
        else:
            filtered_products = all_products
        
        # Pagination
        total = len(filtered_products)
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        page_products = filtered_products[start_idx:end_idx]
        
        return self.response.paginated(
            items=page_products,
            page=page,
            page_size=page_size,
            total=total
        )
