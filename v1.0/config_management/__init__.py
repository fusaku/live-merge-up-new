#!/usr/bin/env python3
"""
配置管理模块
"""

from .config_manager import get_config_manager
from .config import *

__all__ = ['get_config_manager']