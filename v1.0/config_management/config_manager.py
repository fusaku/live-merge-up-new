#!/usr/bin/env python3
"""
配置管理器 - 统一对外接口
"""
import logging
import threading
from typing import Dict, Any, Optional
from .services.config_service import ConfigService

log = logging.getLogger(__name__)

class ConfigManager:
    """配置管理器"""
    
    def __init__(self):
        self.config_service = ConfigService()
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        return self.config_service.get_config(key, default)
    
    def set_system_config(self, key: str, value: Any, description: str = '') -> bool:
        """设置系统配置"""
        return self.config_service.set_system_config(key, value, description)
    
    def get_configs_by_category(self, category: str) -> Dict[str, Any]:
        """按分类获取配置"""
        return self.config_service.get_configs_by_category(category)
    
    def refresh_cache(self):
        """刷新缓存"""
        self.config_service.refresh_cache()

# 单例模式
_config_manager = None
_lock = threading.Lock()

def get_config_manager() -> ConfigManager:
    """获取配置管理器实例"""
    global _config_manager
    if _config_manager is None:
        with _lock:
            if _config_manager is None:
                _config_manager = ConfigManager()
    return _config_manager