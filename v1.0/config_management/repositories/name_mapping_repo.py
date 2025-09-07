#!/usr/bin/env python3
"""
姓名映射仓库
"""
from .base_repository import BaseRepository
from typing import List, Dict, Any, Optional

class NameMappingRepository(BaseRepository):
    """姓名映射仓库"""
    
    def find_all(self) -> List[Dict[str, Any]]:
        sql = """
        SELECT japanese_name, english_name, romaji_name, group_name, is_active
        FROM name_mappings
        WHERE is_active = 1
        ORDER BY group_name, japanese_name
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'japanese_name': row[0],
                'english_name': row[1],
                'romaji_name': row[2] or '',
                'group_name': row[3] or '',
                'is_active': bool(row[4])
            }
            for row in rows
        ]
    
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        """根据日文名查找映射"""
        return self.find_by_japanese_name(key)
    
    def find_by_japanese_name(self, japanese_name: str) -> Optional[Dict[str, Any]]:
        """根据日文名获取映射"""
        sql = """
        SELECT japanese_name, english_name, romaji_name, group_name, is_active
        FROM name_mappings
        WHERE japanese_name = :japanese_name AND is_active = 1
        """
        row = self.db.fetch_one(sql, {'japanese_name': japanese_name})
        if row:
            return {
                'japanese_name': row[0],
                'english_name': row[1],
                'romaji_name': row[2] or '',
                'group_name': row[3] or '',
                'is_active': bool(row[4])
            }
        return None
    
    def find_by_english_name(self, english_name: str) -> Optional[Dict[str, Any]]:
        """根据英文名获取映射"""
        sql = """
        SELECT japanese_name, english_name, romaji_name, group_name, is_active
        FROM name_mappings
        WHERE english_name = :english_name AND is_active = 1
        """
        row = self.db.fetch_one(sql, {'english_name': english_name})
        if row:
            return {
                'japanese_name': row[0],
                'english_name': row[1],
                'romaji_name': row[2] or '',
                'group_name': row[3] or '',
                'is_active': bool(row[4])
            }
        return None
    
    def find_by_group(self, group_name: str) -> List[Dict[str, Any]]:
        """根据团体名获取所有成员映射"""
        sql = """
        SELECT japanese_name, english_name, romaji_name, group_name, is_active
        FROM name_mappings
        WHERE group_name = :group_name AND is_active = 1
        ORDER BY japanese_name
        """
        rows = self.db.fetch_all(sql, {'group_name': group_name})
        return [
            {
                'japanese_name': row[0],
                'english_name': row[1],
                'romaji_name': row[2] or '',
                'group_name': row[3] or '',
                'is_active': bool(row[4])
            }
            for row in rows
        ]
    
    def save(self, japanese_name: str, english_name: str, 
             romaji_name: str = '', group_name: str = '') -> bool:
        """保存姓名映射"""
        # 检查是否存在
        existing = self.find_by_japanese_name(japanese_name)
        if existing:
            return self._update(japanese_name, english_name, romaji_name, group_name)
        else:
            return self._insert(japanese_name, english_name, romaji_name, group_name)
    
    def _insert(self, japanese_name: str, english_name: str, 
                romaji_name: str, group_name: str) -> bool:
        sql = """
        INSERT INTO name_mappings (japanese_name, english_name, romaji_name, group_name)
        VALUES (:japanese_name, :english_name, :romaji_name, :group_name)
        """
        return self.db.execute_update(sql, {
            'japanese_name': japanese_name,
            'english_name': english_name,
            'romaji_name': romaji_name,
            'group_name': group_name
        })
    
    def _update(self, japanese_name: str, english_name: str, 
                romaji_name: str, group_name: str) -> bool:
        sql = """
        UPDATE name_mappings
        SET english_name = :english_name, romaji_name = :romaji_name,
            group_name = :group_name, updated_at = CURRENT_TIMESTAMP
        WHERE japanese_name = :japanese_name
        """
        return self.db.execute_update(sql, {
            'japanese_name': japanese_name,
            'english_name': english_name,
            'romaji_name': romaji_name,
            'group_name': group_name
        })
    
    def delete(self, japanese_name: str) -> bool:
        """软删除姓名映射（设置为非活跃状态）"""
        sql = """
        UPDATE name_mappings
        SET is_active = 0, updated_at = CURRENT_TIMESTAMP
        WHERE japanese_name = :japanese_name
        """
        return self.db.execute_update(sql, {'japanese_name': japanese_name})
    
    def hard_delete(self, japanese_name: str) -> bool:
        """硬删除姓名映射"""
        sql = "DELETE FROM name_mappings WHERE japanese_name = :japanese_name"
        return self.db.execute_update(sql, {'japanese_name': japanese_name})
    
    def get_all_groups(self) -> List[str]:
        """获取所有团体名称"""
        sql = """
        SELECT DISTINCT group_name
        FROM name_mappings
        WHERE group_name IS NOT NULL AND group_name != '' AND is_active = 1
        ORDER BY group_name
        """
        rows = self.db.fetch_all(sql)
        return [row[0] for row in rows]
    
    def search_by_partial_name(self, partial_name: str, search_type: str = 'all') -> List[Dict[str, Any]]:
        """根据部分名称搜索映射
        
        Args:
            partial_name: 部分名称
            search_type: 搜索类型 ('japanese', 'english', 'romaji', 'all')
        """
        if search_type == 'japanese':
            sql = """
            SELECT japanese_name, english_name, romaji_name, group_name, is_active
            FROM name_mappings
            WHERE japanese_name LIKE :pattern AND is_active = 1
            ORDER BY japanese_name
            """
        elif search_type == 'english':
            sql = """
            SELECT japanese_name, english_name, romaji_name, group_name, is_active
            FROM name_mappings
            WHERE english_name LIKE :pattern AND is_active = 1
            ORDER BY english_name
            """
        elif search_type == 'romaji':
            sql = """
            SELECT japanese_name, english_name, romaji_name, group_name, is_active
            FROM name_mappings
            WHERE romaji_name LIKE :pattern AND is_active = 1
            ORDER BY romaji_name
            """
        else:  # 'all'
            sql = """
            SELECT japanese_name, english_name, romaji_name, group_name, is_active
            FROM name_mappings
            WHERE (japanese_name LIKE :pattern OR english_name LIKE :pattern 
                   OR romaji_name LIKE :pattern) AND is_active = 1
            ORDER BY japanese_name
            """
        
        pattern = f'%{partial_name}%'
        rows = self.db.fetch_all(sql, {'pattern': pattern})
        return [
            {
                'japanese_name': row[0],
                'english_name': row[1],
                'romaji_name': row[2] or '',
                'group_name': row[3] or '',
                'is_active': bool(row[4])
            }
            for row in rows
        ]
    
    def batch_import(self, mappings: List[Dict[str, str]]) -> Dict[str, int]:
        """批量导入姓名映射
        
        Args:
            mappings: 映射列表，每个元素包含japanese_name, english_name等字段
            
        Returns:
            Dict包含成功、失败、跳过的数量统计
        """
        stats = {'success': 0, 'failed': 0, 'skipped': 0}
        
        for mapping in mappings:
            japanese_name = mapping.get('japanese_name', '').strip()
            english_name = mapping.get('english_name', '').strip()
            
            if not japanese_name or not english_name:
                stats['skipped'] += 1
                continue
            
            # 检查是否已存在
            existing = self.find_by_japanese_name(japanese_name)
            if existing:
                stats['skipped'] += 1
                continue
            
            romaji_name = mapping.get('romaji_name', '').strip()
            group_name = mapping.get('group_name', '').strip()
            
            if self.save(japanese_name, english_name, romaji_name, group_name):
                stats['success'] += 1
            else:
                stats['failed'] += 1
        
        return stats
    
    def get_english_name(self, japanese_name: str) -> Optional[str]:
        """根据日文名获取英文名（简化方法）"""
        mapping = self.find_by_japanese_name(japanese_name)
        return mapping['english_name'] if mapping else None