#!/usr/bin/env python3
"""
FFmpeg配置仓库
"""
from .base_repository import BaseRepository
from ..utils.type_converter import TypeConverter
from typing import List, Dict, Any, Optional

class FFmpegConfigRepository(BaseRepository):
    """FFmpeg配置仓库"""
    
    def find_all(self) -> List[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, config_type, description
        FROM ffmpeg_config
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
    
    def find_by_key(self, key: str) -> Optional[Dict[str, Any]]:
        sql = """
        SELECT config_key, config_value, config_type, description
        FROM ffmpeg_config
        WHERE config_key = :key
        """
        row = self.db.fetch_one(sql, {'key': key})
        if row:
            return {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or ''
            }
        return None
    
    def save(self, key: str, value: Any, config_type: str = 'string', description: str = '') -> bool:
        """保存FFmpeg配置"""
        # 检查是否存在
        existing = self.find_by_key(key)
        if existing:
            return self._update(key, value)
        else:
            return self._insert(key, value, config_type, description)
    
    def _insert(self, key: str, value: Any, config_type: str, description: str) -> bool:
        sql = """
        INSERT INTO ffmpeg_config (config_key, config_value, config_type, description)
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
        UPDATE ffmpeg_config
        SET config_value = :value, updated_at = CURRENT_TIMESTAMP
        WHERE config_key = :key
        """
        return self.db.execute_update(sql, {'key': key, 'value': str(value)})
    
    def delete(self, key: str) -> bool:
        sql = "DELETE FROM ffmpeg_config WHERE config_key = :key"
        return self.db.execute_update(sql, {'key': key})
    
    def find_by_type(self, config_type: str) -> List[Dict[str, Any]]:
        """按类型查找FFmpeg配置"""
        sql = """
        SELECT config_key, config_value, config_type, description
        FROM ffmpeg_config
        WHERE config_type = :type
        ORDER BY config_key
        """
        rows = self.db.fetch_all(sql, {'type': config_type})
        return [
            {
                'key': row[0],
                'value': TypeConverter.safe_convert(row[1], row[2], row[0]),
                'type': row[2],
                'description': row[3] or ''
            }
            for row in rows
        ]
    
    def get_codec_configs(self) -> Dict[str, Any]:
        """获取编解码器相关配置"""
        configs = {}
        codec_keys = [
            'FFMPEG_VIDEO_CODEC', 'FFMPEG_AUDIO_CODEC', 'FFMPEG_CRF',
            'FFMPEG_PRESET', 'FFMPEG_OUTPUT_FORMAT'
        ]
        
        for key in codec_keys:
            config = self.find_by_key(key)
            if config:
                configs[key] = config['value']
        
        return configs
    
    def get_performance_configs(self) -> Dict[str, Any]:
        """获取性能相关配置"""
        configs = {}
        performance_keys = [
            'FFMPEG_THREADS', 'FFMPEG_BUFFER_SIZE', 'FFMPEG_MAX_MUXING_QUEUE_SIZE'
        ]
        
        for key in performance_keys:
            config = self.find_by_key(key)
            if config:
                configs[key] = config['value']
        
        return configs
    
    def validate_codec_config(self, codec_type: str, codec_value: str) -> bool:
        """验证编解码器配置是否有效"""
        valid_video_codecs = ['h264', 'h265', 'libx264', 'libx265', 'copy']
        valid_audio_codecs = ['aac', 'mp3', 'libmp3lame', 'copy']
        
        if codec_type == 'video':
            return codec_value.lower() in valid_video_codecs
        elif codec_type == 'audio':
            return codec_value.lower() in valid_audio_codecs
        
        return True