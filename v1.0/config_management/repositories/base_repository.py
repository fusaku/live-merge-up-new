#!/usr/bin/env python3
"""
基础仓库类
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from utils.db_helper import DatabaseHelper

class BaseRepository(ABC):
    """基础仓库类"""
    
    def __init__(self):
        self.db = DatabaseHelper()
    
    @abstractmethod
    def find_all(self) -> List[Dict[str, Any]]:
        """获取所有配置项"""
        pass
    
    @abstractmethod
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        """根据键获取配置项"""
        pass
    
    @abstractmethod
    def save(self, key: str, value: Any, **kwargs) -> bool:
        """保存配置项"""
        pass
    
    @abstractmethod
    def delete(self, key: str) -> bool:
        """删除配置项"""
        pass