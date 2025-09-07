#!/usr/bin/env python3
"""
数据库连接管理模块
负责Oracle数据库的连接池管理和基础连接操作
"""

import os
import oracledb
import logging
import subprocess
from typing import Optional

# 设置日志
log = logging.getLogger(__name__)

# 全局变量
_connection_pool = None
_env_loaded = False
_thick_mode_initialized = False

def initialize_oracle_thick_mode():
    """初始化 Oracle thick mode"""
    global _thick_mode_initialized
    if _thick_mode_initialized:
        return True
    
    try:
        # 设置可能的 Oracle 客户端库路径
        oracle_lib_paths = [
            "/opt/oracle/instantclient_21_6",
            "/opt/oracle/instantclient_19_8", 
            "/usr/lib/oracle/21/client64/lib",
            "/usr/lib/oracle/19.3/client64/lib"
        ]
        
        # 尝试找到 Oracle 客户端库
        lib_dir = None
        for path in oracle_lib_paths:
            if os.path.exists(path):
                lib_dir = path
                print(f"找到 Oracle 客户端库: {path}")
                break
        
        # 初始化 Oracle 客户端
        if lib_dir:
            oracledb.init_oracle_client(lib_dir=lib_dir)
        else:
            # 尝试默认路径
            oracledb.init_oracle_client()
        
        print("Oracle thick mode 初始化成功")
        _thick_mode_initialized = True
        return True
        
    except Exception as e:
        print(f"Oracle thick mode 初始化失败: {e}")
        return False

def load_env_from_script(script_path='set_env.sh'):
    """从shell脚本文件中读取环境变量"""
    global _env_loaded
    if _env_loaded:
        return
    
    try:
        print(f"正在查找脚本文件: {script_path}")
        if not os.path.exists(script_path):
            print(f"环境变量脚本文件不存在: {script_path}")
            script_path = os.path.join(os.getcwd(), script_path)
            if not os.path.exists(script_path):
                print(f"绝对路径也不存在: {script_path}")
                return
                
        print(f"找到脚本文件: {script_path}")
        
        # 执行脚本并获取环境变量
        result = subprocess.run(['bash', '-c', f'source {script_path} && env'], 
                              capture_output=True, text=True, check=True)
        
        # 解析输出，只设置Oracle相关的环境变量
        oracle_vars_found = 0
        for line in result.stdout.split('\n'):
            if '=' in line and ('ORACLE_' in line or 'TNS_ADMIN' in line):
                key, value = line.split('=', 1)
                os.environ[key] = value
                oracle_vars_found += 1
                print(f"已加载环境变量: {key} = {value[:20]}...")
        
        print(f"共加载了 {oracle_vars_found} 个Oracle环境变量")
                
    except Exception as e:
        print(f"加载环境变量脚本失败: {e}")
    
    _env_loaded = True

def get_db_credentials() -> dict:
    """获取数据库连接凭据"""
    load_env_from_script()
    
    return {
        'user': os.getenv('ORACLE_DB_USER'),
        'password': os.getenv('ORACLE_DB_PASSWORD'),
        'dsn': os.getenv('ORACLE_DB_DSN'),
        'tns_admin': os.getenv('TNS_ADMIN')
    }

def validate_credentials() -> bool:
    """验证数据库连接凭据是否完整"""
    creds = get_db_credentials()
    required_fields = ['user', 'password', 'dsn']
    return all(creds.get(field) for field in required_fields)

def get_connection_pool():
    """获取连接池，如果不存在则创建"""
    global _connection_pool
    
    if _connection_pool is None:
        # 确保 thick mode 已初始化
        if not _thick_mode_initialized:
            if not initialize_oracle_thick_mode():
                print("警告: thick mode 初始化失败，尝试使用 thin mode")
        
        if not validate_credentials():
            raise ValueError("数据库连接凭据不完整，请检查环境变量")
        
        creds = get_db_credentials()
        print(f"创建连接池 - 用户: {creds['user']}, DSN: {creds['dsn']}")
        
        # 设置 TNS_ADMIN 环境变量（thick mode 需要）
        if creds.get('tns_admin'):
            os.environ['TNS_ADMIN'] = creds['tns_admin']
            print(f"设置 TNS_ADMIN: {creds['tns_admin']}")
        
        try:
            _connection_pool = oracledb.create_pool(
                user=creds['user'],
                password=creds['password'],
                dsn=creds['dsn'],
                min=1,
                max=5,
                increment=1,
                ping_interval=60,  # 每60秒ping一次保持连接
                timeout=300,       # 5分钟超时
                getmode=oracledb.POOL_GETMODE_WAIT  # 等待可用连接而不是立即失败
            )
            
            # 测试连接池
            print("测试连接池...")
            with _connection_pool.acquire() as test_conn:
                with test_conn.cursor() as cursor:
                    cursor.execute("SELECT 'CONNECTION_OK' FROM DUAL")
                    result = cursor.fetchone()
                    print(f"连接池测试成功: {result[0]}")
            
            log.info("数据库连接池创建并测试成功")
            
        except Exception as e:
            log.error(f"创建数据库连接池失败: {e}")
            print(f"详细错误: {type(e).__name__}: {str(e)}")
            raise
    
    return _connection_pool

def get_connection():
    """从连接池获取数据库连接"""
    try:
        pool = get_connection_pool()
        return pool.acquire()
    except Exception as e:
        log.error(f"获取数据库连接失败: {e}")
        # 连接失败时重置连接池，强制下次重新创建
        global _connection_pool
        _connection_pool = None
        raise

def test_connection() -> bool:
    """测试数据库连接是否正常"""
    try:
        with get_connection() as conn:
            with conn.cursor() as cursor:
                cursor.execute("SELECT 1 FROM DUAL")
                cursor.fetchone()
        log.info("数据库连接测试成功")
        return True
    except Exception as e:
        log.error(f"数据库连接测试失败: {e}")
        return False

def close_connection_pool():
    """关闭连接池"""
    global _connection_pool
    if _connection_pool:
        try:
            _connection_pool.close()
            _connection_pool = None
            log.info("数据库连接池已关闭")
        except Exception as e:
            log.error(f"关闭数据库连接池失败: {e}")

def check_environment() -> bool:
    """检查环境变量设置"""
    load_env_from_script()
    
    print("检查环境变量...")
    env_vars = ['ORACLE_DB_USER', 'ORACLE_DB_PASSWORD', 'ORACLE_DB_DSN', 'TNS_ADMIN']
    
    all_set = True
    for var in env_vars:
        value = os.getenv(var)
        if value:
            if 'PASSWORD' in var:
                display_value = '*' * len(value)
            elif len(value) > 20:
                display_value = value[:10] + '...' + value[-5:]
            else:
                display_value = value
            print(f"✓ {var} = {display_value}")
        else:
            if var == 'TNS_ADMIN':
                print(f"- {var} = 未设置 (可选)")
            else:
                print(f"✗ {var} = 未设置")
                all_set = False
    
    return all_set