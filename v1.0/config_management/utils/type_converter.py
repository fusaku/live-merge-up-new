#!/usr/bin/env python3
"""
类型转换工具
"""
import json
import logging
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)

class TypeConverter:
    @staticmethod
    def safe_convert(value, config_type: str, key: str = "", default=None) -> Any:
        """安全的类型转换"""
        try:
            if config_type == 'int':
                return int(value) if value else 0
            elif config_type == 'float':
                return float(value) if value else 0.0
            elif config_type in ('bool', 'boolean'):
                return str(value).lower() in ('true', '1', 'yes') if value else False
            elif config_type == 'json':
                return json.loads(value) if value else {}
            elif config_type == 'path':
                return Path(value) if value else Path('')
            else:
                return str(value) if value is not None else (default or '')
        except (ValueError, TypeError, json.JSONDecodeError) as e:
            log.warning(f"配置 {key} 类型转换失败: {e}")
            return default or TypeConverter._get_default_value(config_type)
    
    @staticmethod
    def _get_default_value(config_type: str) -> Any:
        """获取类型的默认值"""
        defaults = {
            'int': 0,
            'float': 0.0,
            'bool': False,
            'boolean': False,
            'json': {},
            'path': Path(''),
            'string': ''
        }
        return defaults.get(config_type, '')