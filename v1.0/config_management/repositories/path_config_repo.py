#!/usr/bin/env python3
"""
路径配置仓库
"""
from pathlib import Path
from .base_repository import BaseRepository
from typing import List, Dict, Any, Optional

class PathConfigRepository(BaseRepository):
    """路径配置仓库"""
    
    def find_all(self) -> List[Dict[str, Any]]:
        sql = """
        SELECT path_key, path_value, description, is_directory, is_required
        FROM path_config
        ORDER BY path_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': Path(row[1]),
                'description': row[2] or '',
                'is_directory': bool(row[3]),
                'is_required': bool(row[4])
            }
            for row in rows
        ]
    
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        sql = """
        SELECT path_key, path_value, description, is_directory, is_required
        FROM path_config
        WHERE path_key = :key
        """
        row = self.db.fetch_one(sql, {'key': key})
        if row:
            return {
                'key': row[0],
                'value': Path(row[1]),
                'description': row[2] or '',
                'is_directory': bool(row[3]),
                'is_required': bool(row[4])
            }
        return None
    
    def save(self, key: str, path: str, description: str = '', is_directory: bool = True) -> bool:
        """保存路径配置"""
        # 检查是否存在
        existing = self.find_by_key(key)
        if existing:
            return self._update(key, path)
        else:
            return self._insert(key, path, description, is_directory)
    
    def _insert(self, key: str, path: str, description: str, is_directory: bool) -> bool:
        sql = """
        INSERT INTO path_config (path_key, path_value, description, is_directory)
        VALUES (:key, :path, :description, :is_directory)
        """
        return self.db.execute_update(sql, {
            'key': key,
            'path': str(path),
            'description': description,
            'is_directory': 1 if is_directory else 0
        })
    
    def _update(self, key: str, path: str) -> bool:
        sql = """
        UPDATE path_config
        SET path_value = :path, updated_at = CURRENT_TIMESTAMP
        WHERE path_key = :key
        """
        return self.db.execute_update(sql, {'key': key, 'path': str(path)})
    
    def delete(self, key: str) -> bool:
        sql = "DELETE FROM path_config WHERE path_key = :key"
        return self.db.execute_update(sql, {'key': key})
    
    def find_directories_only(self) -> List[Dict[str, Any]]:
        """只获取目录路径配置"""
        sql = """
        SELECT path_key, path_value, description
        FROM path_config
        WHERE is_directory = 1
        ORDER BY path_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': Path(row[1]),
                'description': row[2] or ''
            }
            for row in rows
        ]
    
    def find_files_only(self) -> List[Dict[str, Any]]:
        """只获取文件路径配置"""
        sql = """
        SELECT path_key, path_value, description
        FROM path_config
        WHERE is_directory = 0
        ORDER BY path_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': Path(row[1]),
                'description': row[2] or ''
            }
            for row in rows
        ]