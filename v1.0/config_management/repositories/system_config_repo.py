#!/usr/bin/env python3
"""
系统配置仓库
"""
from .base_repository import BaseRepository
from ..utils.type_converter import TypeConverter
from typing import List, Dict, Any, Optional

class SystemConfigRepository(BaseRepository):
    """系统配置仓库"""
    
    def find_all(self) -> List[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, config_type, description, is_required
        FROM system_config
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or '',
                'is_required': bool(row[4])
            }
            for row in rows
        ]
    
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, config_type, description, is_required
        FROM system_config
        WHERE config_key = :key
        """
        row = self.db.fetch_one(sql, {'key': key})
        if row:
            return {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or '',
                'is_required': bool(row[4])
            }
        return None
    
    def save(self, key: str, value: Any, config_type: str = 'string', description: str = '') -> bool:
        # 检查是否存在
        existing = self.find_by_key(key)
        if existing:
            return self._update(key, value)
        else:
            return self._insert(key, value, config_type, description)
    
    def _insert(self, key: str, value: Any, config_type: str, description: str) -> bool:
        sql = """
        INSERT INTO system_config (config_key, config_value, config_type, description)
        VALUES (:key, :value, :type, :desc)
        """
        return self.db.execute_update(sql, {
            'key': key,
            'value': str(value),
            'type': config_type,
            'desc': description
        })
    
    def _update(self, key: str, value: Any) -> bool:
        sql = """
        UPDATE system_config
        SET config_value = :value, updated_at = CURRENT_TIMESTAMP
        WHERE config_key = :key
        """
        return self.db.execute_update(sql, {'key': key, 'value': str(value)})
    
    def delete(self, key: str) -> bool:
        sql = "DELETE FROM system_config WHERE config_key = :key"
        return self.db.execute_update(sql, {'key': key})