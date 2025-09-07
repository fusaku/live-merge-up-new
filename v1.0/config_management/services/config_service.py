#!/usr/bin/env python3
"""
配置服务 - 核心业务逻辑
"""
import logging
from typing import Dict, Any, Optional, List
from .cache_service import CacheService
from ..repositories.system_config_repo import SystemConfigRepository
from ..repositories.path_config_repo import PathConfigRepository
from ..repositories.monitor_config_repo import MonitorConfigRepository
from ..repositories.ffmpeg_config_repo import FFmpegConfigRepository
from ..repositories.youtube_config_repo import YouTubeConfigRepository

log = logging.getLogger(__name__)

class ConfigService:
    """配置服务"""
    
    def __init__(self):
        self.cache = CacheService()
        
        # 初始化各个仓库
        self.system_repo = SystemConfigRepository()
        self.path_repo = PathConfigRepository()
        self.monitor_repo = MonitorConfigRepository()
        self.ffmpeg_repo = FFmpegConfigRepository()
        self.youtube_repo = YouTubeConfigRepository()
        
        self._cache_initialized = False
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """获取配置项"""
        self._ensure_cache_initialized()
        
        value = self.cache.get(key)
        return value if value is not None else default
    
    def set_system_config(self, key: str, value: Any, description: str = '') -> bool:
        """设置系统配置"""
        config_type = self._infer_type(value)
        success = self.system_repo.save(key, value, config_type, description)
        
        if success:
            # 更新缓存
            converted_value = self._convert_value(value, config_type)
            self.cache.put(key, converted_value)
        
        return success
    
    def get_configs_by_category(self, category: str) -> Dict[str, Any]:
        """按分类获取配置"""
        self._ensure_cache_initialized()
        
        configs = {}
        
        if category == 'system':
            system_configs = self.system_repo.find_all()
            for config in system_configs:
                configs[config['key']] = config['value']
        
        elif category == 'paths':
            path_configs = self.path_repo.find_all()
            for config in path_configs:
                configs[config['key']] = config['value']
        
        elif category == 'monitor':
            monitor_configs = self.monitor_repo.find_all()
            for config in monitor_configs:
                configs[config['key']] = config['value']
        
        elif category == 'ffmpeg':
            ffmpeg_configs = self.ffmpeg_repo.find_all()
            for config in ffmpeg_configs:
                configs[config['key']] = config['value']
        
        elif category == 'youtube':
            youtube_configs = self.youtube_repo.find_all()
            for config in youtube_configs:
                configs[config['key']] = config['value']
        
        return configs
    
    def refresh_cache(self):
        """刷新缓存"""
        self.cache.clear()
        self._load_all_configs()
        log.info("配置缓存刷新完成")
    
    def _ensure_cache_initialized(self):
        """确保缓存已初始化"""
        if not self._cache_initialized:
            self._load_all_configs()
            self._cache_initialized = True
    
    def _load_all_configs(self):
        """加载所有配置到缓存"""
        all_configs = {}
        
        # 加载各类配置
        for repo in [self.system_repo, self.path_repo, self.monitor_repo, 
                    self.ffmpeg_repo, self.youtube_repo]:
            configs = repo.find_all()
            for config in configs:
                all_configs[config['key']] = config['value']
        
        # 批量更新缓存
        self.cache.update_batch(all_configs)
        log.info(f"已加载 {len(all_configs)} 项配置到缓存")
    
    def _infer_type(self, value: Any) -> str:
        """推断配置类型"""
        if isinstance(value, bool):
            return 'bool'
        elif isinstance(value, int):
            return 'int'
        elif isinstance(value, float):
            return 'float'
        elif isinstance(value, (dict, list)):
            return 'json'
        else:
            return 'string'
    
    def _convert_value(self, value: Any, config_type: str) -> Any:
        """转换值"""
        from utils.type_converter import TypeConverter
        return TypeConverter.safe_convert(str(value), config_type)