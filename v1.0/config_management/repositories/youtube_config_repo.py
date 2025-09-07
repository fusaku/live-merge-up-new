#!/usr/bin/env python3
"""
YouTube配置仓库
"""
from .base_repository import BaseRepository
from ..utils.type_converter import TypeConverter
from typing import List, Dict, Any, Optional

class YouTubeConfigRepository(BaseRepository):
    """YouTube配置仓库"""
    
    def find_all(self) -> List[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, config_type, description, is_sensitive
        FROM youtube_config
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or '',
                'is_sensitive': bool(row[4])
            }
            for row in rows
        ]
    
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, config_type, description, is_sensitive
        FROM youtube_config
        WHERE config_key = :key
        """
        row = self.db.fetch_one(sql, {'key': key})
        if row:
            return {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or '',
                'is_sensitive': bool(row[4])
            }
        return None
    
    def save(self, key: str, value: Any, config_type: str = 'string', 
             description: str = '', is_sensitive: bool = False) -> bool:
        """保存YouTube配置"""
        # 检查是否存在
        existing = self.find_by_key(key)
        if existing:
            return self._update(key, value)
        else:
            return self._insert(key, value, config_type, description, is_sensitive)
    
    def _insert(self, key: str, value: Any, config_type: str, 
                description: str, is_sensitive: bool) -> bool:
        sql = """
        INSERT INTO youtube_config (config_key, config_value, config_type, description, is_sensitive)
        VALUES (:key, :value, :type, :desc, :sensitive)
        """
        return self.db.execute_update(sql, {
            'key': key,
            'value': str(value),
            'type': config_type,
            'desc': description,
            'sensitive': 1 if is_sensitive else 0
        })
    
    def _update(self, key: str, value: Any) -> bool:
        sql = """
        UPDATE youtube_config
        SET config_value = :value, updated_at = CURRENT_TIMESTAMP
        WHERE config_key = :key
        """
        return self.db.execute_update(sql, {'key': key, 'value': str(value)})
    
    def delete(self, key: str) -> bool:
        sql = "DELETE FROM youtube_config WHERE config_key = :key"
        return self.db.execute_update(sql, {'key': key})
    
    def find_sensitive_configs(self) -> List[Dict[str, Any]]:
        """获取敏感配置项"""
        sql = """
        SELECT config_key, config_value, config_type, description
        FROM youtube_config
        WHERE is_sensitive = 1
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': '***HIDDEN***' if row[1] else '',  # 隐藏敏感值
                'type': row[2],
                'description': row[3] or ''
            }
            for row in rows
        ]
    
    def find_public_configs(self) -> List[Dict[str, Any]]:
        """获取非敏感配置项"""
        sql = """
        SELECT config_key, config_value, config_type, description
        FROM youtube_config
        WHERE is_sensitive = 0
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql)
        return [
            {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or ''
            }
            for row in rows
        ]
    
    def get_auth_configs(self) -> Dict[str, Any]:
        """获取认证相关配置"""
        configs = {}
        auth_keys = [
            'YOUTUBE_CLIENT_ID', 'YOUTUBE_CLIENT_SECRET', 'YOUTUBE_API_KEY',
            'YOUTUBE_CREDENTIALS_PATH'
        ]
        
        for key in auth_keys:
            config = self.find_by_key(key)
            if config:
                # 敏感信息不返回实际值
                if config['is_sensitive']:
                    configs[key] = '***CONFIGURED***' if config['value'] else ''
                else:
                    configs[key] = config['value']
        
        return configs
    
    def get_upload_defaults(self) -> Dict[str, Any]:
        """获取上传默认设置"""
        configs = {}
        default_keys = [
            'YOUTUBE_DEFAULT_PRIVACY', 'YOUTUBE_DEFAULT_CATEGORY',
            'YOUTUBE_DEFAULT_LANGUAGE'
        ]
        
        for key in default_keys:
            config = self.find_by_key(key)
            if config:
                configs[key] = config['value']
        
        return configs

# YouTube视频配置文件相关操作
class YouTubeVideoProfileRepository:
    """YouTube视频配置文件仓库"""
    
    def __init__(self):
        from utils.db_helper import DatabaseHelper
        self.db = DatabaseHelper()
    
    def find_all_profiles(self) -> List[Dict[str, Any]]:
        """获取所有YouTube配置文件"""
        sql = """
        SELECT profile_name, title_template, description_template,
               category_id, privacy_status, playlist_id, is_active
        FROM youtube_video_defaults
        ORDER BY profile_name
        """
        rows = self.db.fetch_all(sql)
        profiles = []
        
        for row in rows:
            profile = {
                'profile_name': row[0],
                'title_template': row[1] or '',
                'description_template': row[2] or '',
                'category_id': row[3],
                'privacy_status': row[4],
                'playlist_id': row[5],
                'is_active': bool(row[6]),
                'tags': self.get_profile_tags(row[0])
            }
            profiles.append(profile)
        
        return profiles
    
    def find_profile_by_name(self, profile_name: str) -> Optional[Dict[str, Any]]:
        """根据名称获取配置文件"""
        sql = """
        SELECT profile_name, title_template, description_template,
               category_id, privacy_status, playlist_id, is_active
        FROM youtube_video_defaults
        WHERE profile_name = :name
        """
        row = self.db.fetch_one(sql, {'name': profile_name})
        if row:
            return {
                'profile_name': row[0],
                'title_template': row[1] or '',
                'description_template': row[2] or '',
                'category_id': row[3],
                'privacy_status': row[4],
                'playlist_id': row[5],
                'is_active': bool(row[6]),
                'tags': self.get_profile_tags(row[0])
            }
        return None
    
    def save_profile(self, profile_name: str, title_template: str = '',
                    description_template: str = '', category_id: str = '',
                    privacy_status: str = 'public', playlist_id: str = '',
                    tags: List[str] = None) -> bool:
        """保存YouTube配置文件"""
        # 检查是否存在
        existing = self.find_profile_by_name(profile_name)
        
        if existing:
            success = self._update_profile(profile_name, title_template, description_template,
                                         category_id, privacy_status, playlist_id)
        else:
            success = self._insert_profile(profile_name, title_template, description_template,
                                         category_id, privacy_status, playlist_id)
        
        # 更新标签
        if success and tags is not None:
            self._update_profile_tags(profile_name, tags)
        
        return success
    
    def _insert_profile(self, profile_name: str, title_template: str,
                       description_template: str, category_id: str,
                       privacy_status: str, playlist_id: str) -> bool:
        sql = """
        INSERT INTO youtube_video_defaults (profile_name, title_template, description_template,
                                           category_id, privacy_status, playlist_id)
        VALUES (:name, :title, :desc, :category, :privacy, :playlist)
        """
        return self.db.execute_update(sql, {
            'name': profile_name,
            'title': title_template,
            'desc': description_template,
            'category': category_id,
            'privacy': privacy_status,
            'playlist': playlist_id
        })
    
    def _update_profile(self, profile_name: str, title_template: str,
                       description_template: str, category_id: str,
                       privacy_status: str, playlist_id: str) -> bool:
        sql = """
        UPDATE youtube_video_defaults
        SET title_template = :title, description_template = :desc,
            category_id = :category, privacy_status = :privacy,
            playlist_id = :playlist, updated_at = CURRENT_TIMESTAMP
        WHERE profile_name = :name
        """
        return self.db.execute_update(sql, {
            'name': profile_name,
            'title': title_template,
            'desc': description_template,
            'category': category_id,
            'privacy': privacy_status,
            'playlist': playlist_id
        })
    
    def get_profile_tags(self, profile_name: str) -> List[str]:
        """获取配置文件的标签"""
        sql = """
        SELECT tag_value
        FROM youtube_tags
        WHERE profile_name = :name AND is_active = 1
        ORDER BY sort_order, tag_value
        """
        rows = self.db.fetch_all(sql, {'name': profile_name})
        return [row[0] for row in rows]
    
    def _update_profile_tags(self, profile_name: str, tags: List[str]) -> bool:
        """更新配置文件标签"""
        # 先删除旧标签
        delete_sql = "DELETE FROM youtube_tags WHERE profile_name = :name"
        self.db.execute_update(delete_sql, {'name': profile_name})
        
        # 插入新标签
        if not tags:
            return True
        
        insert_sql = """
        INSERT INTO youtube_tags (profile_name, tag_value, sort_order)
        VALUES (:name, :tag, :order)
        """
        
        for i, tag in enumerate(tags):
            if not self.db.execute_update(insert_sql, {
                'name': profile_name,
                'tag': tag,
                'order': i
            }):
                return False
        
        return True
    
    def delete_profile(self, profile_name: str) -> bool:
        """删除配置文件"""
        # 先删除标签
        self._update_profile_tags(profile_name, [])
        
        # 删除配置文件
        sql = "DELETE FROM youtube_video_defaults WHERE profile_name = :name"
        return self.db.execute_update(sql, {'name': profile_name})