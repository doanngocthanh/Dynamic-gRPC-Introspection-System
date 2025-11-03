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
