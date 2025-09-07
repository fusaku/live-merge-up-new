#!/usr/bin/env python3
"""
配置映射和业务逻辑模块
负责数据类型转换、缓存管理和对外提供配置管理接口
优化版本：使用连接复用减少数据库连接次数
"""

import logging
import json
import threading
import time
import db_operations as db_ops
from pathlib import Path
from typing import Dict, Any, Optional, List, Union

log = logging.getLogger(__name__)


class ConfigManager:
    """配置管理器类"""
    
    def __init__(self):
        self._cache = {}
        self._lock = threading.Lock()
        
        # 初始化时不立即刷新缓存，延迟到第一次使用
        self._cache_initialized = False
    
    def _ensure_cache_initialized(self):
        """确保缓存已初始化（延迟初始化）"""
        if not self._cache_initialized:
            with self._lock:
                if not self._cache_initialized:
                    max_retries = 3
                    for attempt in range(max_retries):
                        try:
                            self._refresh_cache_internal()
                            self._cache_initialized = True
                            break
                        except Exception as e:
                            if attempt == max_retries - 1:
                                log.error(f"初始化配置管理器失败: {e}")
                                # 使用空缓存，避免程序崩溃
                                self._cache = {}
                                self._cache_initialized = True
                            else:
                                log.warning(f"初始化配置管理器重试 {attempt + 1}/{max_retries}: {e}")
                                time.sleep(0.5 * (2 ** attempt))
    
    def refresh_cache(self):
        """刷新配置缓存（公共接口）"""
        with self._lock:
            self._refresh_cache_internal()
    
    def _refresh_cache_internal(self):
        """内部刷新配置缓存方法 - 使用单一连接"""
        try:
            new_cache = {}
            
            # 使用单一连接加载所有配置
            conn = None
            try:
                conn = db_ops._get_direct_connection()
                log.info("开始使用单一连接加载所有配置...")
                
                self._load_all_configs_with_connection(new_cache, conn)
                
            finally:
                if conn:
                    conn.close()

            # 原子性地更新缓存
            self._cache = new_cache
            log.info(f"配置缓存刷新完成，共加载 {len(self._cache)} 项配置")

        except Exception as e:
            log.error(f"刷新配置缓存失败: {e}")
            raise

    def _load_all_configs_with_connection(self, cache_dict, conn):
        """使用单一连接加载所有配置"""
        try:
            with conn.cursor() as cursor:
                # 加载系统配置
                self._load_system_configs_with_cursor(cache_dict, cursor)
                
                # 加载路径配置
                self._load_path_configs_with_cursor(cache_dict, cursor)
                
                # 加载监控配置
                self._load_monitor_configs_with_cursor(cache_dict, cursor)
                
                # 加载FFmpeg配置
                self._load_ffmpeg_configs_with_cursor(cache_dict, cursor)
                
                # 加载YouTube配置
                self._load_youtube_configs_with_cursor(cache_dict, cursor)
                
        except Exception as e:
            log.error(f"使用单一连接加载配置失败: {e}")
            raise

    def _load_system_configs_with_cursor(self, cache_dict, cursor):
        """使用游标加载系统配置"""
        try:
            sql = """
            SELECT config_key, config_value, config_type, description, is_required
            FROM system_config
            ORDER BY config_key
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            for row in rows:
                key = row[0]
                value = row[1]
                config_type = row[2]
                # 类型转换
                value = self._safe_convert(value, config_type, key)              
                cache_dict[key] = value
                
            log.info(f"加载系统配置: {len(rows)} 项")
        except Exception as e:
            log.warning(f"加载系统配置失败: {e}")

    def _load_path_configs_with_cursor(self, cache_dict, cursor):
        """使用游标加载路径配置"""
        try:
            sql = """
            SELECT path_key, path_value, description, is_directory, is_required
            FROM path_config
            ORDER BY path_key
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            for row in rows:
                key = row[0]
                value = Path(row[1])
                cache_dict[key] = value
                
            log.info(f"加载路径配置: {len(rows)} 项")
        except Exception as e:
            log.warning(f"加载路径配置失败: {e}")

    def _load_monitor_configs_with_cursor(self, cache_dict, cursor):
        """使用游标加载监控配置"""
        try:
            sql = """
            SELECT config_key, config_value, unit, description, min_value, max_value
            FROM monitor_config
            ORDER BY config_key
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            for row in rows:
                key = row[0]
                value = float(row[1])
                cache_dict[key] = value
                
            log.info(f"加载监控配置: {len(rows)} 项")
        except Exception as e:
            log.warning(f"加载监控配置失败: {e}")

    def _load_ffmpeg_configs_with_cursor(self, cache_dict, cursor):
        """使用游标加载FFmpeg配置"""
        try:
            sql = """
            SELECT config_key, config_value, config_type, description
            FROM ffmpeg_config
            ORDER BY config_key
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            for row in rows:
                key = row[0]
                value = row[1]
                config_type = row[2]
                # 类型转换
                value = self._safe_convert(value, config_type, key)
                cache_dict[key] = value
                
            log.info(f"加载FFmpeg配置: {len(rows)} 项")
        except Exception as e:
            log.warning(f"加载FFmpeg配置失败: {e}")

    def _load_youtube_configs_with_cursor(self, cache_dict, cursor):
        """使用游标加载YouTube配置"""
        try:
            sql = """
            SELECT config_key, config_value, config_type, description, is_sensitive
            FROM youtube_config
            ORDER BY config_key
            """
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            for row in rows:
                key = row[0]
                value = row[1]
                config_type = row[2]
                # 类型转换
                value = self._safe_convert(value, config_type, key)
                cache_dict[key] = value
                
            log.info(f"加载YouTube配置: {len(rows)} 项")
        except Exception as e:
            log.warning(f"加载YouTube配置失败: {e}")

    def _safe_convert(self, value, config_type, key="", default=None):
        """安全的类型转换"""
        try:
            if config_type == 'int':
                return int(value) if value else 0
            elif config_type == 'float':
                return float(value) if value else 0.0
            elif config_type == 'bool' or config_type == 'boolean':
                return value.lower() in ('true', '1', 'yes') if value else False
            elif config_type == 'json':
                return json.loads(value) if value else {}
            else:
                return str(value) if value is not None else default
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            log.warning(f"配置 {key} 类型转换失败 {config_type}: {e}, 使用默认值")
            return default if default is not None else (0 if config_type in ['int', 'float'] else False if config_type in ['bool', 'boolean'] else {})

    def get_config(self, key: str, default: Any = None) -> Any:
        """获取单个配置项的值"""
        self._ensure_cache_initialized()
        return self._cache.get(key, default)
    
    def get_configs_by_category(self, category: str) -> Dict[str, Any]:
        """按分类获取配置（基于键名前缀或约定）"""
        self._ensure_cache_initialized()
        configs = {}
        
        if category == 'system':
            # 系统配置通常以system_开头或者是通用配置
            system_keys = ['debug_mode', 'log_level', 'max_workers', 'timeout']
            for key in self._cache:
                if key.startswith('system_') or key in system_keys:
                    configs[key] = self._cache[key]
        
        elif category == 'paths':
            # 路径配置
            for key, value in self._cache.items():
                if isinstance(value, Path):
                    configs[key] = value
        
        elif category == 'monitor':
            # 监控配置通常以monitor_或check_开头
            for key in self._cache:
                if key.startswith(('monitor_', 'check_', 'interval_', 'timeout_')):
                    configs[key] = self._cache[key]
        
        elif category == 'ffmpeg':
            # FFmpeg配置
            for key in self._cache:
                if key.startswith('ffmpeg_'):
                    configs[key] = self._cache[key]
        
        elif category == 'youtube':
            # YouTube配置
            for key in self._cache:
                if key.startswith('youtube_'):
                    configs[key] = self._cache[key]
        
        return configs
    
    def get_all_configs(self) -> Dict[str, Any]:
        """获取所有配置"""
        self._ensure_cache_initialized()
        return self._cache.copy()
    
    # 其他方法保持不变...
    def set_system_config(self, key: str, value: Any, description: str = '', 
                         config_type: str = 'string') -> bool:
        """设置系统配置"""
        try:
            # 自动推断类型
            if config_type == 'string' and value is not None:
                if isinstance(value, bool):
                    config_type = 'bool'
                    value = str(value).lower()
                elif isinstance(value, int):
                    config_type = 'int'
                    value = str(value)
                elif isinstance(value, float):
                    config_type = 'float'
                    value = str(value)
                elif isinstance(value, (dict, list)):
                    config_type = 'json'
                    import json
                    value = json.dumps(value)
                else:
                    value = str(value)
            
            # 检查是否已存在
            existing = db_ops.fetch_one(
                "SELECT config_key FROM system_config WHERE config_key = :key",
                {'key': key}
            )
            
            if existing:
                success = db_ops.update_system_config(key, value)
            else:
                success = db_ops.insert_system_config(key, value, config_type, description)
            
            if success:
                # 刷新缓存
                with self._lock:
                    self._refresh_cache_internal()
                return True
            return False
            
        except Exception as e:
            log.error(f"设置系统配置失败 {key}: {e}")
            return False
    
    def get_youtube_profiles(self) -> List[Dict[str, Any]]:
        """获取YouTube视频配置文件"""
        return db_ops.get_youtube_profiles()
    
    def get_name_mapping(self, japanese_name: str) -> Optional[str]:
        """根据日文名获取英文名"""
        mapping = db_ops.get_name_mapping_by_japanese(japanese_name)
        return mapping['english_name'] if mapping else None
    
    def get_categories(self) -> List[Dict[str, Any]]:
        """获取所有配置分类"""
        return db_ops.get_categories()


# 全局配置管理器实例
_config_manager = None
_lock = threading.Lock()

def get_config_manager() -> ConfigManager:
    """获取配置管理器实例（线程安全的单例模式）"""
    global _config_manager
    if _config_manager is None:
        with _lock:
            if _config_manager is None:
                _config_manager = ConfigManager()
    return _config_manager