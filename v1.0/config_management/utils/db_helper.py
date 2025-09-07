#!/usr/bin/env python3
"""
数据库操作帮助类 - 提供基础SQL执行方法
"""
import logging
from typing import List, Dict, Any, Optional, Tuple
from db_connection import _get_direct_connection
import time

log = logging.getLogger(__name__)

class DatabaseHelper:
    @staticmethod
    def execute_with_retry(func, max_retries=2):
        """带重试的数据库操作"""
        for attempt in range(max_retries):
            try:
                return func()
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                log.warning(f"数据库操作重试 {attempt + 1}/{max_retries}: {e}")
                time.sleep(0.5)

    @staticmethod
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
        
        return DatabaseHelper.execute_with_retry(_execute)

    @staticmethod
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
        
        return DatabaseHelper.execute_with_retry(_execute)

    @staticmethod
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
            return DatabaseHelper.execute_with_retry(_execute)
        except Exception as e:
            log.error(f"执行更新失败: {e}")
            return False