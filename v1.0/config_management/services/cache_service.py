#!/usr/bin/env python3
"""
缓存服务
"""
import threading
from typing import Dict, Any, Optional

class CacheService:
    """内存缓存服务"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._lock = threading.Lock()
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        with self._lock:
            return self._cache.get(key)
    
    def put(self, key: str, value: Any) -> None:
        """设置缓存值"""
        with self._lock:
            self._cache[key] = value
    
    def remove(self, key: str) -> None:
        """删除缓存项"""
        with self._lock:
            self._cache.pop(key, None)
    
    def clear(self) -> None:
        """清空缓存"""
        with self._lock:
            self._cache.clear()
    
    def size(self) -> int:
        """获取缓存大小"""
        with self._lock:
            return len(self._cache)
    
    def update_batch(self, data: Dict[str, Any]) -> None:
        """批量更新缓存"""
        with self._lock:
            self._cache.update(data)