#!/usr/bin/env python3
"""
配置管理命令行工具 - 重构版
使用新的分层架构
"""

import os
import sys
import argparse
from pathlib import Path
import json
import time
from datetime import datetime

# 添加当前目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from .config_manager import get_config_manager
    from ...db_connection import check_environment, test_connection
    from .services.config_service import ConfigService
except ImportError as e:
    print(f"导入失败: {e}")
    print("请确保所有依赖模块都在正确位置")
    sys.exit(1)


class ConfigCLI:
    """配置管理CLI类"""
    
    def __init__(self):
        self.manager = get_config_manager()
        self.service = self.manager.config_service
    
    def list_categories(self) -> bool:
        """列出所有配置分类"""
        try:
            categories = [
                ('system', '系统配置', '基础系统参数和开关'),
                ('paths', '路径配置', '文件和目录路径设置'),
                ('monitor', '监控配置', '监控间隔和阈值设置'),
                ('ffmpeg', 'FFmpeg配置', '视频处理相关配置'),
                ('youtube', 'YouTube配置', 'YouTube API和上传设置')
            ]
            
            print("配置分类:")
            print("-" * 60)
            for name, display_name, description in categories:
                print(f"{name:<15} {display_name:<20} {description}")
            return True
        except Exception as e:
            print(f"获取配置分类失败: {e}")
            return False
    
    def list_configs_by_category(self, category=None) -> bool:
        """按分类列出配置"""
        try:
            print("验证数据库连接...")
            if not test_connection():
                print("数据库连接失败")
                return False
            
            if category:
                configs = self.manager.get_configs_by_category(category)
                print(f"分类 '{category}' 的配置:")
                print("-" * 80)
                if not configs:
                    print("  (无配置项)")
                else:
                    for key, value in sorted(configs.items()):
                        str_value = str(value)
                        if len(str_value) > 50:
                            str_value = str_value[:47] + "..."
                        print(f"  {key:<38} = {str_value}")
            else:
                # 显示所有分类的配置
                categories = ['system', 'paths', 'monitor', 'ffmpeg', 'youtube']
                for cat in categories:
                    configs = self.manager.get_configs_by_category(cat)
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
    
    def get_config_value(self, key: str) -> bool:
        """获取单个配置项的值"""
        try:
            value = self.manager.get_config(key)
            if value is None:
                print(f"配置项 '{key}' 不存在")
                return False
            print(f"{key} = {value}")
            print(f"类型: {type(value).__name__}")
            return True
        except Exception as e:
            print(f"获取配置项失败: {e}")
            return False
    
    def set_system_config(self, key: str, value: str, description: str = '') -> bool:
        """设置系统配置"""
        try:
            # 尝试智能转换类型
            converted_value = self._smart_convert(value)
            
            success = self.manager.set_system_config(key, converted_value, description)
            if success:
                print(f"系统配置 '{key}' 设置成功")
                print(f"  值: {converted_value} (类型: {type(converted_value).__name__})")
                return True
            else:
                print(f"系统配置 '{key}' 设置失败")
                return False
        except Exception as e:
            print(f"设置系统配置失败: {e}")
            return False
    
    def refresh_cache(self) -> bool:
        """刷新配置缓存"""
        try:
            print("正在刷新配置缓存...")
            self.manager.refresh_cache()
            
            # 显示缓存统计
            cache_size = self.service.cache.size()
            print(f"配置缓存刷新成功，当前缓存项数: {cache_size}")
            return True
        except Exception as e:
            print(f"刷新配置缓存失败: {e}")
            return False
    
    def test_database(self) -> bool:
        """测试数据库连接和配置加载"""
        try:
            print("=== 数据库连接测试 ===")
            
            # 基础连接测试
            print("1. 测试基础连接...")
            if not test_connection():
                print("   ✗ 数据库连接失败")
                return False
            print("   ✓ 数据库连接成功")
            
            # 配置加载测试
            print("2. 测试配置加载...")
            start_time = time.time()
            
            categories = ['system', 'paths', 'monitor', 'ffmpeg', 'youtube']
            total_configs = 0
            
            for category in categories:
                configs = self.manager.get_configs_by_category(category)
                count = len(configs)
                total_configs += count
                print(f"   {category}: {count} 项配置")
            
            load_time = time.time() - start_time
            print(f"   ✓ 总共加载 {total_configs} 项配置 (耗时: {load_time:.3f}秒)")
            
            # 缓存测试
            print("3. 测试缓存功能...")
            cache_size = self.service.cache.size()
            print(f"   ✓ 当前缓存大小: {cache_size} 项")
            
            return True
        except Exception as e:
            print(f"数据库测试失败: {e}")
            return False
    
    def backup_configs(self, output_file: str = None) -> bool:
        """备份所有配置到JSON文件"""
        try:
            if not output_file:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_file = f"config_backup_{timestamp}.json"
            
            print(f"正在备份配置到: {output_file}")
            
            # 收集所有配置
            backup_data = {
                'timestamp': datetime.now().isoformat(),
                'version': '1.0',
                'configs': {}
            }
            
            categories = ['system', 'paths', 'monitor', 'ffmpeg', 'youtube']
            total_configs = 0
            
            for category in categories:
                configs = self.manager.get_configs_by_category(category)
                backup_data['configs'][category] = {}
                
                for key, value in configs.items():
                    # 处理特殊类型
                    if isinstance(value, Path):
                        backup_data['configs'][category][key] = {
                            'value': str(value),
                            'type': 'path'
                        }
                    else:
                        backup_data['configs'][category][key] = {
                            'value': value,
                            'type': type(value).__name__
                        }
                
                total_configs += len(configs)
                print(f"  {category}: {len(configs)} 项配置")
            
            # 写入文件
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(backup_data, f, indent=2, ensure_ascii=False)
            
            print(f"✓ 配置备份完成")
            print(f"  总配置项数: {total_configs}")
            print(f"  备份文件: {output_file}")
            print(f"  文件大小: {os.path.getsize(output_file)} 字节")
            
            return True
        except Exception as e:
            print(f"配置备份失败: {e}")
            return False
    
    def show_cache_stats(self) -> bool:
        """显示缓存统计信息"""
        try:
            cache_size = self.service.cache.size()
            print(f"缓存统计信息:")
            print(f"  缓存项数量: {cache_size}")
            print(f"  缓存初始化状态: {'已初始化' if self.service._cache_initialized else '未初始化'}")
            
            # 按分类统计
            categories = ['system', 'paths', 'monitor', 'ffmpeg', 'youtube']
            print(f"\n按分类统计:")
            for category in categories:
                configs = self.manager.get_configs_by_category(category)
                print(f"  {category}: {len(configs)} 项")
            
            return True
        except Exception as e:
            print(f"获取缓存统计失败: {e}")
            return False
    
    def _smart_convert(self, value: str):
        """智能类型转换"""
        # 尝试转换为不同类型
        value = value.strip()
        
        # 布尔值
        if value.lower() in ('true', 'false', 'yes', 'no', '1', '0'):
            return value.lower() in ('true', 'yes', '1')
        
        # 整数
        try:
            if '.' not in value:
                return int(value)
        except ValueError:
            pass
        
        # 浮点数
        try:
            return float(value)
        except ValueError:
            pass
        
        # JSON对象或数组
        if value.startswith(('{', '[')):
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                pass
        
        # 默认返回字符串
        return value


def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='配置管理命令行工具 (重构版)',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  %(prog)s list                    # 列出所有配置
  %(prog)s list --category system # 列出系统配置
  %(prog)s get DEBUG_MODE         # 获取特定配置
  %(prog)s set MAX_WORKERS 8      # 设置配置项
  %(prog)s test                   # 测试数据库连接
  %(prog)s backup                 # 备份配置
  %(prog)s cache-refresh          # 刷新缓存
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 分类命令
    subparsers.add_parser('categories', help='列出所有配置分类')
    
    # 列出配置
    list_parser = subparsers.add_parser('list', help='列出配置项')
    list_parser.add_argument('--category', choices=['system', 'paths', 'monitor', 'ffmpeg', 'youtube'],
                           help='指定配置分类')
    
    # 获取配置
    get_parser = subparsers.add_parser('get', help='获取配置项的值')
    get_parser.add_argument('key', help='配置项名称')
    
    # 设置配置
    set_parser = subparsers.add_parser('set', help='设置系统配置')
    set_parser.add_argument('key', help='配置项名称')
    set_parser.add_argument('value', help='配置项值')
    set_parser.add_argument('--description', default='', help='配置项描述')
    
    # 缓存管理
    subparsers.add_parser('cache-refresh', help='刷新配置缓存')
    subparsers.add_parser('cache-stats', help='显示缓存统计信息')
    
    # 其他命令
    subparsers.add_parser('test', help='测试数据库连接和配置加载')
    
    backup_parser = subparsers.add_parser('backup', help='备份配置到JSON文件')
    backup_parser.add_argument('--output', help='输出文件名')
    
    subparsers.add_parser('env', help='检查环境变量设置')
    
    return parser


def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # 环境检查命令不需要数据库连接
    if args.command == 'env':
        return 0 if check_environment() else 1
    
    # 其他命令需要检查环境和数据库连接
    print("检查运行环境...")
    if not check_environment():
        print("环境变量检查失败，请运行 'python config_tool.py env' 查看详情")
        return 1
    
    # 创建CLI实例
    try:
        cli = ConfigCLI()
    except Exception as e:
        print(f"初始化配置管理器失败: {e}")
        return 1
    
    # 执行相应命令
    success = True
    
    try:
        if args.command == 'categories':
            success = cli.list_categories()
        elif args.command == 'list':
            success = cli.list_configs_by_category(args.category)
        elif args.command == 'get':
            success = cli.get_config_value(args.key)
        elif args.command == 'set':
            success = cli.set_system_config(args.key, args.value, args.description)
        elif args.command == 'cache-refresh':
            success = cli.refresh_cache()
        elif args.command == 'cache-stats':
            success = cli.show_cache_stats()
        elif args.command == 'test':
            success = cli.test_database()
        elif args.command == 'backup':
            success = cli.backup_configs(args.output)
        else:
            parser.print_help()
            return 1
            
    except KeyboardInterrupt:
        print("\n操作被用户中断")
        return 1
    except Exception as e:
        print(f"执行命令时发生错误: {e}")
        return 1
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())