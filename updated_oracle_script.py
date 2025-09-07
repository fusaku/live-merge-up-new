#!/usr/bin/env python3
"""
多表配置管理工具
支持分类管理不同类型的配置
"""

import os
import sys
import argparse
from pathlib import Path
import json
import time

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

try:
    from config_mapper import get_config_manager, log
    from db_connection import check_environment, test_connection
except ImportError as e:
    print(f"导入配置管理器失败: {e}")
    print("请确保config_mapper.py、db_connection.py、db_operations.py在同一目录下，并且已安装oracledb包")
    sys.exit(1)

def list_categories():
    """列出所有配置分类"""
    try:
        manager = get_config_manager()
        categories = manager.get_categories()
        
        print("配置分类:")
        print("-" * 60)
        for cat in categories:
            print(f"{cat['name']:<15} {cat['display_name']:<20} {cat['description']}")
        return True
    except Exception as e:
        print(f"获取配置分类失败: {e}")
        return False

def list_configs_by_category(category=None):
    """按分类列出配置"""
    try:
        print("验证数据库连接稳定性...")
        for i in range(3):
            if test_connection():
                print(f"连接验证 {i+1}/3 成功")
            else:
                print("连接不稳定，退出")
                return 1
            time.sleep(0.1)
        
        manager = get_config_manager()
        
        if category:
            configs = manager.get_configs_by_category(category)
            print(f"分类 '{category}' 的配置:")
            print("-" * 80)
            for key, value in sorted(configs.items()):
                str_value = str(value)
                if len(str_value) > 50:
                    str_value = str_value[:47] + "..."
                print(f"{key:<40} = {str_value}")
        else:
            # 显示所有分类的配置
            categories = ['system', 'paths', 'monitor', 'ffmpeg', 'youtube']
            for cat in categories:
                configs = manager.get_configs_by_category(cat)
                if configs:
                    print(f"\n=== {cat.upper()} 配置 ===")
                    for key, value in sorted(configs.items()):
                        str_value = str(value)
                        if len(str_value) > 50:
                            str_value = str_value[:47] + "..."
                        print(f"  {key:<38} = {str_value}")
        
        return True
    except Exception as e:
        print(f"获取配置列表失败: {e}")
        return False

def get_config_value(key):
    """获取单个配置项的值"""
    try:
        manager = get_config_manager()
        value = manager.get_config(key)
        if value is None:
            print(f"配置项 '{key}' 不存在")
            return False
        print(f"{key} = {value}")
        return True
    except Exception as e:
        print(f"获取配置项失败: {e}")
        return False

def set_system_config(key, value, description=''):
    """设置系统配置"""
    try:
        manager = get_config_manager()
        success = manager.set_system_config(key, value, description)
        if success:
            print(f"系统配置 '{key}' 设置成功")
            return True
        else:
            print(f"系统配置 '{key}' 设置失败")
            return False
    except Exception as e:
        print(f"设置系统配置失败: {e}")
        return False

def set_path_config(key, path, description='', is_directory=True):
    """设置路径配置"""
    try:
        manager = get_config_manager()
        success = manager.set_path_config(key, path, description, is_directory)
        if success:
            print(f"路径配置 '{key}' 设置成功")
            return True
        else:
            print(f"路径配置 '{key}' 设置失败")
            return False
    except Exception as e:
        print(f"设置路径配置失败: {e}")
        return False

def set_monitor_config(key, value, unit='seconds', description=''):
    """设置监控配置"""
    try:
        manager = get_config_manager()
        success = manager.set_monitor_config(key, float(value), unit, description)
        if success:
            print(f"监控配置 '{key}' 设置成功")
            return True
        else:
            print(f"监控配置 '{key}' 设置失败")
            return False
    except Exception as e:
        print(f"设置监控配置失败: {e}")
        return False

def list_youtube_profiles():
    """列出YouTube配置文件"""
    try:
        manager = get_config_manager()
        profiles = manager.get_youtube_profiles()
        
        print("YouTube配置文件:")
        print("-" * 80)
        for profile in profiles:
            status = "✓" if profile['is_active'] else "✗"
            print(f"{status} {profile['profile_name']:<15} {profile['privacy_status']:<10} {profile['category_id']}")
            if profile['title_template']:
                print(f"    标题模板: {profile['title_template']}")
            if profile['tags']:
                print(f"    标签: {', '.join(profile['tags'])}")
            print()
        
        return True
    except Exception as e:
        print(f"获取YouTube配置文件失败: {e}")
        return False

def create_youtube_profile(profile_name, title='', description='', privacy='public', tags=None):
    """创建YouTube配置文件"""
    try:
        manager = get_config_manager()
        
        if tags:
            tag_list = [tag.strip() for tag in tags.split(',')]
        else:
            tag_list = []
        
        success = manager.set_youtube_video_profile(
            profile_name=profile_name,
            title_template=title,
            description_template=description,
            privacy_status=privacy,
            tags=tag_list
        )
        
        if success:
            print(f"YouTube配置文件 '{profile_name}' 创建成功")
            return True
        else:
            print(f"YouTube配置文件 '{profile_name}' 创建失败")
            return False
            
    except Exception as e:
        print(f"创建YouTube配置文件失败: {e}")
        return False

def add_name_mapping(japanese_name, english_name, group=''):
    """添加姓名映射"""
    try:
        manager = get_config_manager()
        success = manager.add_name_mapping(japanese_name, english_name, group_name=group)
        if success:
            print(f"姓名映射 '{japanese_name}' -> '{english_name}' 添加成功")
            return True
        else:
            print(f"姓名映射添加失败")
            return False
    except Exception as e:
        print(f"添加姓名映射失败: {e}")
        return False

def set_notification_config(ntype, key, value, enabled=False, description=''):
    """设置通知配置"""
    try:
        manager = get_config_manager()
        success = manager.set_notification_config(ntype, key, value, enabled, description)
        if success:
            print(f"通知配置 '{ntype}.{key}' 设置成功")
            return True
        else:
            print(f"通知配置 '{ntype}.{key}' 设置失败")
            return False
    except Exception as e:
        print(f"设置通知配置失败: {e}")
        return False

def backup_config():
    """备份配置到JSON文件"""
    from datetime import datetime
    
    try:
        manager = get_config_manager()
        
        # 备份基础配置
        all_configs = manager.get_all_configs()
        
        # 备份YouTube配置文件
        youtube_profiles = manager.get_youtube_profiles()
        
        # 创建备份数据
        backup_data = {
            'timestamp': datetime.now().isoformat(),
            'basic_configs': {},
            'youtube_profiles': youtube_profiles
        }
        
        # 转换Path对象为字符串
        for key, value in all_configs.items():
            if isinstance(value, Path):
                backup_data['basic_configs'][key] = str(value)
            else:
                backup_data['basic_configs'][key] = value
        
        # 创建备份文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"multi_config_backup_{timestamp}.json"
        
        with open(backup_file, 'w', encoding='utf-8') as f:
            json.dump(backup_data, f, indent=2, ensure_ascii=False)
        
        print(f"配置已备份到: {backup_file}")
        return True
        
    except Exception as e:
        print(f"配置备份失败: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='多表Oracle配置管理工具')
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 分类相关命令
    subparsers.add_parser('categories', help='列出所有配置分类')
    
    # 列出配置
    list_parser = subparsers.add_parser('list', help='列出配置项')
    list_parser.add_argument('--category', help='指定分类')
    
    # 获取配置
    get_parser = subparsers.add_parser('get', help='获取配置项的值')
    get_parser.add_argument('key', help='配置项名称')
    
    # 设置系统配置
    sys_parser = subparsers.add_parser('set-system', help='设置系统配置')
    sys_parser.add_argument('key', help='配置项名称')
    sys_parser.add_argument('value', help='配置项值')
    sys_parser.add_argument('--description', default='', help='配置项描述')
    
    # 设置路径配置
    path_parser = subparsers.add_parser('set-path', help='设置路径配置')
    path_parser.add_argument('key', help='配置项名称')
    path_parser.add_argument('path', help='路径值')
    path_parser.add_argument('--description', default='', help='配置项描述')
    path_parser.add_argument('--file', action='store_true', help='是否为文件路径（默认为目录）')
    
    # 设置监控配置
    monitor_parser = subparsers.add_parser('set-monitor', help='设置监控配置')
    monitor_parser.add_argument('key', help='配置项名称')
    monitor_parser.add_argument('value', type=float, help='配置项值')
    monitor_parser.add_argument('--unit', default='seconds', help='单位')
    monitor_parser.add_argument('--description', default='', help='配置项描述')
    
    # YouTube配置文件相关
    subparsers.add_parser('youtube-profiles', help='列出YouTube配置文件')
    
    youtube_parser = subparsers.add_parser('create-youtube-profile', help='创建YouTube配置文件')
    youtube_parser.add_argument('profile_name', help='配置文件名称')
    youtube_parser.add_argument('--title', default='', help='标题模板')
    youtube_parser.add_argument('--description', default='', help='描述模板')
    youtube_parser.add_argument('--privacy', choices=['public', 'private', 'unlisted'], 
                               default='public', help='隐私状态')
    youtube_parser.add_argument('--tags', help='标签（逗号分隔）')
    
    # 姓名映射
    name_parser = subparsers.add_parser('add-name', help='添加姓名映射')
    name_parser.add_argument('japanese_name', help='日文名字')
    name_parser.add_argument('english_name', help='英文名字')
    name_parser.add_argument('--group', default='', help='团体名称')
    
    # 通知配置
    notify_parser = subparsers.add_parser('set-notification', help='设置通知配置')
    notify_parser.add_argument('type', choices=['webhook', 'email', 'discord'], help='通知类型')
    notify_parser.add_argument('key', help='配置键')
    notify_parser.add_argument('value', help='配置值')
    notify_parser.add_argument('--enabled', action='store_true', help='是否启用')
    notify_parser.add_argument('--description', default='', help='配置描述')
    
    # 其他命令
    subparsers.add_parser('test', help='测试数据库连接')
    subparsers.add_parser('backup', help='备份配置到JSON文件')
    subparsers.add_parser('env', help='检查环境变量设置')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # 检查环境变量（除了env命令）
    if args.command != 'env':
        if not check_environment():
            return 1
        
        # 独立测试数据库连接
        print("测试数据库连接...")
        if not test_connection():
            print("数据库连接测试失败，请检查配置")
            return 1
        print("数据库连接测试成功")
    
    # 执行相应命令
    success = True
    
    if args.command == 'categories':
        success = list_categories()
    elif args.command == 'list':
        success = list_configs_by_category(args.category)
    elif args.command == 'get':
        success = get_config_value(args.key)
    elif args.command == 'set-system':
        success = set_system_config(args.key, args.value, args.description)
    elif args.command == 'set-path':
        success = set_path_config(args.key, args.path, args.description, not args.file)
    elif args.command == 'set-monitor':
        success = set_monitor_config(args.key, args.value, args.unit, args.description)
    elif args.command == 'youtube-profiles':
        success = list_youtube_profiles()
    elif args.command == 'create-youtube-profile':
        success = create_youtube_profile(args.profile_name, args.title, 
                                       args.description, args.privacy, args.tags)
    elif args.command == 'add-name':
        success = add_name_mapping(args.japanese_name, args.english_name, args.group)
    elif args.command == 'set-notification':
        success = set_notification_config(args.type, args.key, args.value, 
                                        args.enabled, args.description)
    elif args.command == 'test':
        success = test_connection()
    elif args.command == 'backup':
        success = backup_config()
    elif args.command == 'env':
        success = check_environment()
    
    return 0 if success else 1

if __name__ == '__main__':
    sys.exit(main())