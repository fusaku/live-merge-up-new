#!/usr/bin/env python3
"""
监控配置仓库
"""
from .base_repository import BaseRepository
from typing import List, Dict, Any, Optional

class MonitorConfigRepository(BaseRepository):
    """监控配置仓库"""
    
    def find_all(self) -> List[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, unit, description, min_value, max_value
        FROM monitor_config
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': float(row[1]),
                'unit': row[2] or 'seconds',
                'description': row[3] or '',
                'min_value': row[4],
                'max_value': row[5]
            }
            for row in rows
        ]
    
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, unit, description, min_value, max_value
        FROM monitor_config
        WHERE config_key = :key
        """
        row = self.db.fetch_one(sql, {'key': key})
        if row:
            return {
                'key': row[0],
                'value': float(row[1]),
                'unit': row[2] or 'seconds',
                'description': row[3] or '',
                'min_value': row[4],
                'max_value': row[5]
            }
        return None
    
    def save(self, key: str, value: float, unit: str = 'seconds', description: str = '',
             min_value: Optional[float] = None, max_value: Optional[float] = None) -> bool:
        """保存监控配置"""
        # 检查是否存在
        existing = self.find_by_key(key)
        if existing:
            return self._update(key, value)
        else:
            return self._insert(key, value, unit, description, min_value, max_value)
    
    def _insert(self, key: str, value: float, unit: str, description: str,
                min_value: Optional[float], max_value: Optional[float]) -> bool:
        sql = """
        INSERT INTO monitor_config (config_key, config_value, unit, description, min_value, max_value)
        VALUES (:key, :value, :unit, :description, :min_value, :max_value)
        """
        return self.db.execute_update(sql, {
            'key': key,
            'value': value,
            'unit': unit,
            'description': description,
            'min_value': min_value,
            'max_value': max_value
        })
    
    def _update(self, key: str, value: float) -> bool:
        sql = """
        UPDATE monitor_config
        SET config_value = :value, updated_at = CURRENT_TIMESTAMP
        WHERE config_key = :key
        """
        return self.db.execute_update(sql, {'key': key, 'value': value})
    
    def delete(self, key: str) -> bool:
        sql = "DELETE FROM monitor_config WHERE config_key = :key"
        return self.db.execute_update(sql, {'key': key})
    
    def find_by_unit(self, unit: str) -> List[Dict[str, Any]]:
        """按单位查找监控配置"""
        sql = """
        SELECT config_key, config_value, unit, description, min_value, max_value
        FROM monitor_config
        WHERE unit = :unit
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql, {'unit': unit})
        return [
            {
                'key': row[0],
                'value': float(row[1]),
                'unit': row[2],
                'description': row[3] or '',
                'min_value': row[4],
                'max_value': row[5]
            }
            for row in rows
        ]
    
    def validate_value(self, key: str, value: float) -> bool:
        """验证配置值是否在合理范围内"""
        config = self.find_by_key(key)
        if not config:
            return False
        
        if config['min_value'] is not None and value < config['min_value']:
            return False
        
        if config['max_value'] is not None and value > config['max_value']:
            return False
        
        return True