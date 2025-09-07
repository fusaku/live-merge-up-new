#!/usr/bin/env python3
"""
数据库操作模块
负责所有的SQL查询和数据库CRUD操作
修复版本：使用直接连接而不是连接池
"""

import logging
import sys
import time
import oracledb
from typing import List, Dict, Any, Optional, Tuple

log = logging.getLogger(__name__)
log.setLevel(logging.DEBUG)

# 清除已有 Handler，避免重复打印
if not log.handlers:
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.DEBUG)

    # 自定义 Formatter
    formatter = logging.Formatter(
        "[%(asctime)s - %(filename)s] %(levelname)s: %(message)s",
        datefmt="%m-%d %H:%M:%S"
    )
    ch.setFormatter(formatter)
    log.addHandler(ch)

def _get_direct_connection():
    """获取直接数据库连接"""
    from db_connection import get_db_credentials, initialize_oracle_thick_mode
    import os
    
    # 使用与连接池相同的初始化流程
    if not initialize_oracle_thick_mode():
        print("警告: thick mode 初始化失败，尝试使用 thin mode")
    
    creds = get_db_credentials()
    
    # 设置 TNS_ADMIN 环境变量
    if creds.get('tns_admin'):
        os.environ['TNS_ADMIN'] = creds['tns_admin']
    
    return oracledb.connect(
        user=creds['user'],
        password=creds['password'],
        dsn=creds['dsn']
    )

def execute_with_retry(func, max_retries=1):
    """带重试的数据库操作"""
    for attempt in range(max_retries):
        try:
            return func()
        except Exception as e:
            error_msg = str(e).lower()
            if 'not connected' in error_msg or 'dpy-1001' in error_msg or 'dpi-1010' in error_msg:
                log.warning(f"检测到连接错误，重试中: {e}")
                
            if attempt == max_retries - 1:
                raise
            log.warning(f"数据库操作失败，重试 {attempt + 1}/{max_retries}: {e}")
            time.sleep(0.5 * (2 ** attempt))

# ==================== 基础SQL执行方法 ====================

def fetch_all(sql: str, params: Optional[dict] = None) -> List[Tuple]:
    """执行查询并返回所有结果"""
    def _execute():
        conn = None
        try:
            conn = _get_direct_connection()
            with conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                return cursor.fetchall()
        finally:
            if conn:
                conn.close()
    
    try:
        return execute_with_retry(_execute)
    except Exception as e:
        log.error(f"查询失败: {sql[:50]}... 错误: {e}")
        raise

def fetch_one(sql: str, params: Optional[dict] = None) -> Optional[Tuple]:
    """执行查询并返回单条结果"""
    def _execute():
        conn = None
        try:
            conn = _get_direct_connection()
            with conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                return cursor.fetchone()
        finally:
            if conn:
                conn.close()
    
    try:
        return execute_with_retry(_execute)
    except Exception as e:
        log.error(f"查询失败: {sql[:50]}... 错误: {e}")
        raise

def execute_update(sql: str, params: Optional[dict] = None) -> bool:
    """执行更新操作"""
    def _execute():
        conn = None
        try:
            conn = _get_direct_connection()
            with conn.cursor() as cursor:
                cursor.execute(sql, params or {})
                conn.commit()
                return True
        finally:
            if conn:
                conn.close()
    
    try:
        return execute_with_retry(_execute)
    except Exception as e:
        log.error(f"执行更新失败: {sql[:50]}... 错误: {e}")
        return False

# ==================== 配置分类查询 ====================

def get_categories() -> List[Dict[str, Any]]:
    """获取所有配置分类"""
    sql = """
    SELECT category_name, display_name, description, sort_order, is_active
    FROM config_categories
    WHERE is_active = 1
    ORDER BY sort_order, category_name
    """
    rows = fetch_all(sql)
    return [
        {
            'name': row[0],
            'display_name': row[1],
            'description': row[2] or '',
            'sort_order': row[3],
            'is_active': bool(row[4])
        }
        for row in rows
    ]

# ==================== 系统配置查询 ====================

def get_system_configs() -> List[Dict[str, Any]]:
    """获取所有系统配置"""
    sql = """
    SELECT config_key, config_value, config_type, description, is_required
    FROM system_config
    ORDER BY config_key
    """
    rows = fetch_all(sql)
    return [
        {
            'key': row[0],
            'value': row[1],
            'type': row[2],
            'description': row[3] or '',
            'is_required': bool(row[4])
        }
        for row in rows
    ]

def insert_system_config(key: str, value: str, config_type: str = 'string', description: str = '') -> bool:
    """插入系统配置"""
    sql = """
    INSERT INTO system_config (config_key, config_value, config_type, description)
    VALUES (:key, :value, :config_type, :description)
    """
    return execute_update(sql, {
        'key': key,
        'value': value,
        'config_type': config_type,
        'description': description
    })

def update_system_config(key: str, value: str) -> bool:
    """更新系统配置"""
    sql = """
    UPDATE system_config
    SET config_value = :value, updated_at = CURRENT_TIMESTAMP
    WHERE config_key = :key
    """
    return execute_update(sql, {'key': key, 'value': value})

# ==================== 路径配置查询 ====================

def get_path_configs() -> List[Dict[str, Any]]:
    """获取所有路径配置"""
    sql = """
    SELECT path_key, path_value, description, is_directory, is_required
    FROM path_config
    ORDER BY path_key
    """
    rows = fetch_all(sql)
    return [
        {
            'key': row[0],
            'value': row[1],
            'description': row[2] or '',
            'is_directory': bool(row[3]),
            'is_required': bool(row[4])
        }
        for row in rows
    ]

def insert_path_config(key: str, path: str, description: str = '', is_directory: bool = True) -> bool:
    """插入路径配置"""
    sql = """
    INSERT INTO path_config (path_key, path_value, description, is_directory)
    VALUES (:key, :path, :description, :is_directory)
    """
    return execute_update(sql, {
        'key': key,
        'path': path,
        'description': description,
        'is_directory': 1 if is_directory else 0
    })

def update_path_config(key: str, path: str) -> bool:
    """更新路径配置"""
    sql = """
    UPDATE path_config
    SET path_value = :path, updated_at = CURRENT_TIMESTAMP
    WHERE path_key = :key
    """
    return execute_update(sql, {'key': key, 'path': path})

# ==================== 监控配置查询 ====================

def get_monitor_configs() -> List[Dict[str, Any]]:
    """获取所有监控配置"""
    sql = """
    SELECT config_key, config_value, unit, description, min_value, max_value
    FROM monitor_config
    ORDER BY config_key
    """
    rows = fetch_all(sql)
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

def insert_monitor_config(key: str, value: float, unit: str = 'seconds', description: str = '',
                         min_value: Optional[float] = None, max_value: Optional[float] = None) -> bool:
    """插入监控配置"""
    sql = """
    INSERT INTO monitor_config (config_key, config_value, unit, description, min_value, max_value)
    VALUES (:key, :value, :unit, :description, :min_value, :max_value)
    """
    return execute_update(sql, {
        'key': key,
        'value': value,
        'unit': unit,
        'description': description,
        'min_value': min_value,
        'max_value': max_value
    })

def update_monitor_config(key: str, value: float) -> bool:
    """更新监控配置"""
    sql = """
    UPDATE monitor_config
    SET config_value = :value, updated_at = CURRENT_TIMESTAMP
    WHERE config_key = :key
    """
    return execute_update(sql, {'key': key, 'value': value})

# ==================== FFmpeg配置查询 ====================

def get_ffmpeg_configs() -> List[Dict[str, Any]]:
    """获取所有FFmpeg配置"""
    sql = """
    SELECT config_key, config_value, config_type, description
    FROM ffmpeg_config
    ORDER BY config_key
    """
    rows = fetch_all(sql)
    return [
        {
            'key': row[0],
            'value': row[1],
            'type': row[2],
            'description': row[3] or ''
        }
        for row in rows
    ]

def insert_ffmpeg_config(key: str, value: str, config_type: str = 'string', description: str = '') -> bool:
    """插入FFmpeg配置"""
    sql = """
    INSERT INTO ffmpeg_config (config_key, config_value, config_type, description)
    VALUES (:key, :value, :config_type, :description)
    """
    return execute_update(sql, {
        'key': key,
        'value': value,
        'config_type': config_type,
        'description': description
    })

def update_ffmpeg_config(key: str, value: str) -> bool:
    """更新FFmpeg配置"""
    sql = """
    UPDATE ffmpeg_config
    SET config_value = :value, updated_at = CURRENT_TIMESTAMP
    WHERE config_key = :key
    """
    return execute_update(sql, {'key': key, 'value': value})

# ==================== YouTube配置查询 ====================

def get_youtube_configs() -> List[Dict[str, Any]]:
    """获取所有YouTube配置"""
    sql = """
    SELECT config_key, config_value, config_type, description, is_sensitive
    FROM youtube_config
    ORDER BY config_key
    """
    rows = fetch_all(sql)
    return [
        {
            'key': row[0],
            'value': row[1],
            'type': row[2],
            'description': row[3] or '',
            'is_sensitive': bool(row[4])
        }
        for row in rows
    ]

def insert_youtube_config(key: str, value: str, config_type: str = 'string', 
                         description: str = '', is_sensitive: bool = False) -> bool:
    """插入YouTube配置"""
    sql = """
    INSERT INTO youtube_config (config_key, config_value, config_type, description, is_sensitive)
    VALUES (:key, :value, :config_type, :description, :is_sensitive)
    """
    return execute_update(sql, {
        'key': key,
        'value': value,
        'config_type': config_type,
        'description': description,
        'is_sensitive': 1 if is_sensitive else 0
    })

def update_youtube_config(key: str, value: str) -> bool:
    """更新YouTube配置"""
    sql = """
    UPDATE youtube_config
    SET config_value = :value, updated_at = CURRENT_TIMESTAMP
    WHERE config_key = :key
    """
    return execute_update(sql, {'key': key, 'value': value})

# ==================== YouTube视频配置查询 ====================

def get_youtube_profiles() -> List[Dict[str, Any]]:
    """获取所有YouTube视频配置文件"""
    sql = """
    SELECT profile_name, title_template, description_template, 
           category_id, privacy_status, playlist_id, is_active
    FROM youtube_video_defaults
    ORDER BY profile_name
    """
    rows = fetch_all(sql)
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
            'tags': []
        }
        
        # 获取标签
        tags = get_youtube_tags_by_profile(row[0])
        profile['tags'] = tags
        
        profiles.append(profile)
    
    return profiles

def get_youtube_tags_by_profile(profile_name: str) -> List[str]:
    """获取指定配置文件的标签"""
    sql = """
    SELECT tag_value
    FROM youtube_tags
    WHERE profile_name = :profile_name AND is_active = 1
    ORDER BY sort_order, tag_value
    """
    rows = fetch_all(sql, {'profile_name': profile_name})
    return [row[0] for row in rows]

def insert_youtube_profile(profile_name: str, title_template: str = '', 
                          description_template: str = '', category_id: str = '',
                          privacy_status: str = 'public', playlist_id: str = '') -> bool:
    """插入YouTube视频配置文件"""
    sql = """
    INSERT INTO youtube_video_defaults (profile_name, title_template, description_template,
                                       category_id, privacy_status, playlist_id)
    VALUES (:profile_name, :title_template, :description_template,
            :category_id, :privacy_status, :playlist_id)
    """
    return execute_update(sql, {
        'profile_name': profile_name,
        'title_template': title_template,
        'description_template': description_template,
        'category_id': category_id,
        'privacy_status': privacy_status,
        'playlist_id': playlist_id
    })

def insert_youtube_tags(profile_name: str, tags: List[str]) -> bool:
    """插入YouTube标签"""
    if not tags:
        return True
    
    # 先删除旧标签
    delete_sql = "DELETE FROM youtube_tags WHERE profile_name = :profile_name"
    execute_update(delete_sql, {'profile_name': profile_name})
    
    # 插入新标签
    insert_sql = """
    INSERT INTO youtube_tags (profile_name, tag_value, sort_order)
    VALUES (:profile_name, :tag_value, :sort_order)
    """
    
    for i, tag in enumerate(tags):
        if not execute_update(insert_sql, {
            'profile_name': profile_name,
            'tag_value': tag,
            'sort_order': i
        }):
            return False
    
    return True

# ==================== 姓名映射查询 ====================

def get_name_mappings() -> List[Dict[str, Any]]:
    """获取所有姓名映射"""
    sql = """
    SELECT japanese_name, english_name, romaji_name, group_name, is_active
    FROM name_mappings
    WHERE is_active = 1
    ORDER BY group_name, japanese_name
    """
    rows = fetch_all(sql)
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

def get_name_mapping_by_japanese(japanese_name: str) -> Optional[Dict[str, Any]]:
    """根据日文名获取映射"""
    sql = """
    SELECT japanese_name, english_name, romaji_name, group_name
    FROM name_mappings
    WHERE japanese_name = :japanese_name AND is_active = 1
    """
    row = fetch_one(sql, {'japanese_name': japanese_name})
    if row:
        return {
            'japanese_name': row[0],
            'english_name': row[1],
            'romaji_name': row[2] or '',
            'group_name': row[3] or ''
        }
    return None

def insert_name_mapping(japanese_name: str, english_name: str, 
                       romaji_name: str = '', group_name: str = '') -> bool:
    """插入姓名映射"""
    sql = """
    INSERT INTO name_mappings (japanese_name, english_name, romaji_name, group_name)
    VALUES (:japanese_name, :english_name, :romaji_name, :group_name)
    """
    return execute_update(sql, {
        'japanese_name': japanese_name,
        'english_name': english_name,
        'romaji_name': romaji_name,
        'group_name': group_name
    })

# ==================== 通知配置查询 ====================

def get_notification_configs() -> List[Dict[str, Any]]:
    """获取所有通知配置"""
    sql = """
    SELECT notification_type, config_key, config_value, is_enabled, description
    FROM notification_config
    ORDER BY notification_type, config_key
    """
    rows = fetch_all(sql)
    return [
        {
            'type': row[0],
            'key': row[1],
            'value': row[2],
            'is_enabled': bool(row[3]),
            'description': row[4] or ''
        }
        for row in rows
    ]

def insert_notification_config(notification_type: str, config_key: str, config_value: str,
                              is_enabled: bool = False, description: str = '') -> bool:
    """插入通知配置"""
    sql = """
    INSERT INTO notification_config (notification_type, config_key, config_value, is_enabled, description)
    VALUES (:notification_type, :config_key, :config_value, :is_enabled, :description)
    """
    return execute_update(sql, {
        'notification_type': notification_type,
        'config_key': config_key,
        'config_value': config_value,
        'is_enabled': 1 if is_enabled else 0,
        'description': description
    })

def update_notification_config(notification_type: str, config_key: str, config_value: str) -> bool:
    """更新通知配置"""
    sql = """
    UPDATE notification_config
    SET config_value = :config_value, updated_at = CURRENT_TIMESTAMP
    WHERE notification_type = :notification_type AND config_key = :config_key
    """
    return execute_update(sql, {
        'notification_type': notification_type,
        'config_key': config_key,
        'config_value': config_value
    })