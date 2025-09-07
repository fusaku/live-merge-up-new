#!/usr/bin/env python3
"""
配置文件兼容层 - 从数据库读取配置
"""
from pathlib import Path
import inspect
from datetime import datetime

def log(msg):
    frame = inspect.currentframe().f_back
    filename = frame.f_globals['__file__'].split('/')[-1]
    print(f"[{datetime.now().strftime('%m-%d %H:%M:%S')} - {filename}] {msg}")

# 懒加载配置管理器
def _get_config(key, default=None):
    try:
        import sys
        if 'config_mapper' not in sys.modules:
            import config_mapper
        from config_mapper import get_config_manager
        return get_config_manager().get_config(key, default)
    except Exception as e:
        print(f"获取配置失败 {key}: {e}")
        return default

# ========================= 路径配置 =========================
PARENT_DIR = _get_config('PARENT_DIR', Path("~/Downloads/Showroom/active").expanduser())
OUTPUT_DIR = _get_config('OUTPUT_DIR', Path("~/Videos/merged").expanduser())
SUBTITLE_ROOT = _get_config('SUBTITLE_ROOT', Path("/home/ubuntu/Downloads/Showroom").expanduser())
TEMP_MERGED_DIR = _get_config('TEMP_MERGED_DIR', PARENT_DIR / "temp_merged")

# FFmpeg相关路径
FFMPEG_PATH = _get_config('FFMPEG_PATH', Path("/usr/bin/ffmpeg"))
FFPROBE_PATH = _get_config('FFPROBE_PATH', Path("/usr/bin/ffprobe"))

# 日志目录
LOG_DIR = _get_config('LOG_DIR', Path("~/logs").expanduser())

# ========================= 检查配置 =========================  
CHECK_INTERVAL = _get_config('CHECK_INTERVAL')
LIVE_INACTIVE_THRESHOLD = _get_config('LIVE_INACTIVE_THRESHOLD')
MAX_WORKERS = _get_config('MAX_WORKERS')
LIVE_CHECK_INTERVAL = _get_config('LIVE_CHECK_INTERVAL')
MIN_FILES_FOR_CHECK = _get_config('MIN_FILES_FOR_CHECK')
FILE_STABLE_TIME = _get_config('FILE_STABLE_TIME')
FINAL_INACTIVE_THRESHOLD = _get_config('FINAL_INACTIVE_THRESHOLD')

# ========================= 多文件夹处理配置 =========================
PROCESS_ALL_FOLDERS = _get_config('PROCESS_ALL_FOLDERS')
MAX_CONCURRENT_FOLDERS = _get_config('MAX_CONCURRENT_FOLDERS')
FOLDER_CLEANUP_DELAY = _get_config('FOLDER_CLEANUP_DELAY')

# ========================= 字幕合并配置 =========================
SUBTITLE_SUBPATH = _get_config('SUBTITLE_SUBPATH')

# ========================= 系统配置 =========================
DEBUG_MODE = _get_config('DEBUG_MODE')
LOG_LEVEL = _get_config('LOG_LEVEL')
TIMEOUT = _get_config('TIMEOUT')

# ========================= 监控配置 =========================
MONITOR_ENABLE = _get_config('MONITOR_ENABLE')
MONITOR_INTERVAL = _get_config('MONITOR_INTERVAL')
CHECK_DISK_SPACE = _get_config('CHECK_DISK_SPACE')
MIN_DISK_SPACE_GB = _get_config('MIN_DISK_SPACE_GB')

# ========================= FFmpeg配置 =========================
FFMPEG_VIDEO_CODEC = _get_config('FFMPEG_VIDEO_CODEC')
FFMPEG_AUDIO_CODEC = _get_config('FFMPEG_AUDIO_CODEC')
FFMPEG_CRF = _get_config('FFMPEG_CRF')
FFMPEG_PRESET = _get_config('FFMPEG_PRESET')
FFMPEG_OUTPUT_FORMAT = _get_config('FFMPEG_OUTPUT_FORMAT')

# FFmpeg处理参数
FFMPEG_THREADS = _get_config('FFMPEG_THREADS')
FFMPEG_BUFFER_SIZE = _get_config('FFMPEG_BUFFER_SIZE')
FFMPEG_MAX_MUXING_QUEUE_SIZE = _get_config('FFMPEG_MAX_MUXING_QUEUE_SIZE')

# ========================= YouTube配置 =========================
YOUTUBE_CLIENT_ID = _get_config('YOUTUBE_CLIENT_ID')
YOUTUBE_CLIENT_SECRET = _get_config('YOUTUBE_CLIENT_SECRET')
YOUTUBE_API_KEY = _get_config('YOUTUBE_API_KEY')
YOUTUBE_CREDENTIALS_PATH = _get_config('YOUTUBE_CREDENTIALS_PATH')

# YouTube上传默认设置
YOUTUBE_DEFAULT_PRIVACY = _get_config('YOUTUBE_DEFAULT_PRIVACY')
YOUTUBE_DEFAULT_CATEGORY = _get_config('YOUTUBE_DEFAULT_CATEGORY')
YOUTUBE_DEFAULT_LANGUAGE = _get_config('YOUTUBE_DEFAULT_LANGUAGE')

# ========================= 文件处理配置 =========================
SUPPORTED_VIDEO_EXTENSIONS = _get_config('SUPPORTED_VIDEO_EXTENSIONS')
SUPPORTED_SUBTITLE_EXTENSIONS = _get_config('SUPPORTED_SUBTITLE_EXTENSIONS')

# 文件大小限制
MAX_FILE_SIZE_MB = _get_config('MAX_FILE_SIZE_MB')
MIN_FILE_SIZE_MB = _get_config('MIN_FILE_SIZE_MB')

# ========================= 网络配置 =========================
HTTP_TIMEOUT = _get_config('HTTP_TIMEOUT')
HTTP_RETRIES = _get_config('HTTP_RETRIES')
HTTP_BACKOFF_FACTOR = _get_config('HTTP_BACKOFF_FACTOR')

# 代理配置
HTTP_PROXY = _get_config('HTTP_PROXY')
HTTPS_PROXY = _get_config('HTTPS_PROXY')

# ========================= 通知配置 =========================
NOTIFICATION_ENABLE = _get_config('NOTIFICATION_ENABLE')
WEBHOOK_URL = _get_config('WEBHOOK_URL')
EMAIL_SMTP_SERVER = _get_config('EMAIL_SMTP_SERVER')
EMAIL_SMTP_PORT = _get_config('EMAIL_SMTP_PORT')
EMAIL_USERNAME = _get_config('EMAIL_USERNAME')
EMAIL_PASSWORD = _get_config('EMAIL_PASSWORD')
EMAIL_FROM = _get_config('EMAIL_FROM')
EMAIL_TO = _get_config('EMAIL_TO')

# Discord通知
DISCORD_WEBHOOK_URL = _get_config('DISCORD_WEBHOOK_URL')

# ========================= 数据库配置 =========================
DB_POOL_MIN = _get_config('DB_POOL_MIN')
DB_POOL_MAX = _get_config('DB_POOL_MAX')
DB_POOL_INCREMENT = _get_config('DB_POOL_INCREMENT')
DB_CONNECTION_TIMEOUT = _get_config('DB_CONNECTION_TIMEOUT')

# ========================= 缓存配置 =========================
CACHE_ENABLE = _get_config('CACHE_ENABLE')
CACHE_TTL = _get_config('CACHE_TTL')
CONFIG_CACHE_REFRESH_INTERVAL = _get_config('CONFIG_CACHE_REFRESH_INTERVAL')

# ========================= 安全配置 =========================
ENCRYPT_SENSITIVE_DATA = _get_config('ENCRYPT_SENSITIVE_DATA')
SECRET_KEY = _get_config('SECRET_KEY')

# ========================= 本地化配置 =========================
DEFAULT_TIMEZONE = _get_config('DEFAULT_TIMEZONE')
DEFAULT_LOCALE = _get_config('DEFAULT_LOCALE')
DATE_FORMAT = _get_config('DATE_FORMAT')

# ========================= 性能配置 =========================
ASYNC_MODE = _get_config('ASYNC_MODE')
THREAD_POOL_SIZE = _get_config('THREAD_POOL_SIZE')
PROCESS_POOL_SIZE = _get_config('PROCESS_POOL_SIZE')

# 内存限制
MAX_MEMORY_USAGE_MB = _get_config('MAX_MEMORY_USAGE_MB')
MEMORY_CHECK_INTERVAL = _get_config('MEMORY_CHECK_INTERVAL')

# ========================= 清理配置 =========================
AUTO_CLEANUP = _get_config('AUTO_CLEANUP')
CLEANUP_INTERVAL_HOURS = _get_config('CLEANUP_INTERVAL_HOURS')
KEEP_FILES_DAYS = _get_config('KEEP_FILES_DAYS')
CLEANUP_TEMP_FILES = _get_config('CLEANUP_TEMP_FILES')

# ========================= 错误处理配置 =========================
RETRY_ATTEMPTS = _get_config('RETRY_ATTEMPTS')
RETRY_DELAY = _get_config('RETRY_DELAY')
RETRY_BACKOFF = _get_config('RETRY_BACKOFF')

# ========================= 开发调试配置 =========================
DEVELOPMENT_MODE = _get_config('DEVELOPMENT_MODE')
MOCK_EXTERNAL_SERVICES = _get_config('MOCK_EXTERNAL_SERVICES')
PROFILE_PERFORMANCE = _get_config('PROFILE_PERFORMANCE')

# ========================= 特殊功能配置 =========================
ENABLE_SUBTITLE_TRANSLATION = _get_config('ENABLE_SUBTITLE_TRANSLATION')
TRANSLATION_SERVICE = _get_config('TRANSLATION_SERVICE')
AUTO_GENERATE_THUMBNAILS = _get_config('AUTO_GENERATE_THUMBNAILS')
THUMBNAIL_TIMESTAMPS = _get_config('THUMBNAIL_TIMESTAMPS')

# ========================= 配置验证 =========================
def validate_config():
    """验证关键配置项"""
    errors = []
    warnings = []
    
    # 验证路径存在性
    required_dirs = [PARENT_DIR, OUTPUT_DIR, LOG_DIR]
    for dir_path in required_dirs:
        if not dir_path.exists():
            warnings.append(f"目录不存在: {dir_path}")
    
    # 验证FFmpeg路径
    if not FFMPEG_PATH.exists():
        errors.append(f"FFmpeg未找到: {FFMPEG_PATH}")
    
    # 验证必需配置
    if YOUTUBE_CLIENT_ID and not YOUTUBE_CLIENT_SECRET:
        errors.append("YouTube客户端密钥未配置")
    
    if MAX_WORKERS < 1:
        errors.append("MAX_WORKERS必须大于0")
    
    return errors, warnings

# ========================= 配置热重载支持 =========================
def reload_config():
    """重新加载配置"""
    try:
        from config_mapper import get_config_manager
        manager = get_config_manager()
        manager.refresh_cache()
        log("配置重新加载完成")
        return True
    except Exception as e:
        log(f"配置重新加载失败: {e}")
        return False

# ========================= 配置导出功能 =========================
def export_config_summary():
    """导出配置摘要（隐藏敏感信息）"""
    sensitive_keys = ['PASSWORD', 'SECRET', 'KEY', 'TOKEN', 'CREDENTIALS']
    
    config_summary = {}
    
    # 获取当前模块的所有变量
    current_module = __import__(__name__)
    for key in dir(current_module):
        if key.isupper() and not key.startswith('_'):
            value = getattr(current_module, key)
            
            # 隐藏敏感信息
            if any(sensitive in key for sensitive in sensitive_keys):
                config_summary[key] = "***HIDDEN***" if value else ""
            else:
                config_summary[key] = str(value)
    
    return config_summary

# 模块初始化时的配置验证
if __name__ != "__main__":
    try:
        errors, warnings = validate_config()
        if warnings:
            for warning in warnings:
                log(f"配置警告: {warning}")
        if errors:
            for error in errors:
                log(f"配置错误: {error}")
    except Exception as e:
        log(f"配置验证失败: {e}")