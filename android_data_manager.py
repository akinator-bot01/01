#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android数据管理器
负责数据缓存、网络请求优化和离线存储
"""

import sqlite3
import json
import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import threading
from dataclasses import dataclass, asdict
import pickle
import gzip
from pathlib import Path

@dataclass
class CacheItem:
    """缓存项数据结构"""
    key: str
    data: Any
    timestamp: float
    expire_time: float
    data_type: str = 'json'
    compressed: bool = False

class AndroidDataManager:
    """Android数据管理器"""
    
    def __init__(self, app_name="stock_analysis"):
        self.app_name = app_name
        self.db_lock = threading.Lock()
        self.memory_cache = {}
        self.cache_size_limit = 100  # 内存缓存最大条目数
        
        # 初始化数据库
        self.init_database()
        
        # 清理过期缓存
        self.cleanup_expired_cache()
    
    def get_data_dir(self) -> str:
        """获取数据存储目录"""
        try:
            # Android环境
            from kivy.utils import platform
            if platform == 'android':
                from android.storage import primary_external_storage_path
                data_dir = os.path.join(
                    primary_external_storage_path(),
                    'Android', 'data', 'com.stockanalysis.app', 'files'
                )
            else:
                # 开发环境
                data_dir = os.path.join(os.path.expanduser('~'), f'.{self.app_name}')
        except ImportError:
            # 备用方案
            data_dir = os.path.join(os.path.expanduser('~'), f'.{self.app_name}')
        
        # 确保目录存在
        os.makedirs(data_dir, exist_ok=True)
        return data_dir
    
    def init_database(self):
        """初始化SQLite数据库"""
        db_path = os.path.join(self.get_data_dir(), 'cache.db')
        
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # 创建缓存表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS cache (
                    key TEXT PRIMARY KEY,
                    data BLOB,
                    timestamp REAL,
                    expire_time REAL,
                    data_type TEXT DEFAULT 'json',
                    compressed INTEGER DEFAULT 0
                )
            ''')
            
            # 创建股票数据表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stock_data (
                    symbol TEXT,
                    date TEXT,
                    open_price REAL,
                    high_price REAL,
                    low_price REAL,
                    close_price REAL,
                    volume INTEGER,
                    amount REAL,
                    change_pct REAL,
                    timestamp REAL,
                    PRIMARY KEY (symbol, date)
                )
            ''')
            
            # 创建股票列表表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stock_list (
                    code TEXT PRIMARY KEY,
                    name TEXT,
                    market TEXT,
                    industry TEXT,
                    timestamp REAL
                )
            ''')
            
            # 创建用户配置表
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_config (
                    key TEXT PRIMARY KEY,
                    value TEXT,
                    timestamp REAL
                )
            ''')
            
            conn.commit()
    
    def set_cache(self, key: str, data: Any, expire_hours: int = 24, 
                  compress: bool = False) -> bool:
        """设置缓存"""
        try:
            current_time = time.time()
            expire_time = current_time + (expire_hours * 3600)
            
            # 序列化数据
            if isinstance(data, (dict, list)):
                serialized_data = json.dumps(data, ensure_ascii=False).encode('utf-8')
                data_type = 'json'
            else:
                serialized_data = pickle.dumps(data)
                data_type = 'pickle'
            
            # 压缩数据
            if compress and len(serialized_data) > 1024:  # 大于1KB才压缩
                serialized_data = gzip.compress(serialized_data)
                compressed = True
            else:
                compressed = False
            
            # 存储到数据库
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT OR REPLACE INTO cache 
                        (key, data, timestamp, expire_time, data_type, compressed)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (key, serialized_data, current_time, expire_time, 
                          data_type, int(compressed)))
                    conn.commit()
            
            # 更新内存缓存
            self.memory_cache[key] = CacheItem(
                key=key,
                data=data,
                timestamp=current_time,
                expire_time=expire_time,
                data_type=data_type,
                compressed=compressed
            )
            
            # 限制内存缓存大小
            if len(self.memory_cache) > self.cache_size_limit:
                # 删除最旧的缓存项
                oldest_key = min(self.memory_cache.keys(), 
                                key=lambda k: self.memory_cache[k].timestamp)
                del self.memory_cache[oldest_key]
            
            return True
            
        except Exception as e:
            print(f"设置缓存失败: {e}")
            return False
    
    def get_cache(self, key: str) -> Optional[Any]:
        """获取缓存"""
        try:
            current_time = time.time()
            
            # 先检查内存缓存
            if key in self.memory_cache:
                cache_item = self.memory_cache[key]
                if cache_item.expire_time > current_time:
                    return cache_item.data
                else:
                    # 过期，删除内存缓存
                    del self.memory_cache[key]
            
            # 从数据库获取
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        SELECT data, expire_time, data_type, compressed
                        FROM cache WHERE key = ?
                    ''', (key,))
                    
                    result = cursor.fetchone()
                    if not result:
                        return None
                    
                    data_blob, expire_time, data_type, compressed = result
                    
                    # 检查是否过期
                    if expire_time <= current_time:
                        # 删除过期缓存
                        cursor.execute('DELETE FROM cache WHERE key = ?', (key,))
                        conn.commit()
                        return None
                    
                    # 解压缩数据
                    if compressed:
                        data_blob = gzip.decompress(data_blob)
                    
                    # 反序列化数据
                    if data_type == 'json':
                        data = json.loads(data_blob.decode('utf-8'))
                    else:
                        data = pickle.loads(data_blob)
                    
                    # 更新内存缓存
                    self.memory_cache[key] = CacheItem(
                        key=key,
                        data=data,
                        timestamp=time.time(),
                        expire_time=expire_time,
                        data_type=data_type,
                        compressed=bool(compressed)
                    )
                    
                    return data
                    
        except Exception as e:
            print(f"获取缓存失败: {e}")
            return None
    
    def delete_cache(self, key: str) -> bool:
        """删除缓存"""
        try:
            # 删除内存缓存
            if key in self.memory_cache:
                del self.memory_cache[key]
            
            # 删除数据库缓存
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM cache WHERE key = ?', (key,))
                    conn.commit()
            
            return True
            
        except Exception as e:
            print(f"删除缓存失败: {e}")
            return False
    
    def cleanup_expired_cache(self):
        """清理过期缓存"""
        try:
            current_time = time.time()
            
            # 清理内存缓存
            expired_keys = []
            for key, cache_item in self.memory_cache.items():
                if cache_item.expire_time <= current_time:
                    expired_keys.append(key)
            
            for key in expired_keys:
                del self.memory_cache[key]
            
            # 清理数据库缓存
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM cache WHERE expire_time <= ?', (current_time,))
                    deleted_count = cursor.rowcount
                    conn.commit()
            
            if deleted_count > 0:
                print(f"清理了 {deleted_count} 个过期缓存项")
                
        except Exception as e:
            print(f"清理缓存失败: {e}")
    
    def save_stock_data(self, symbol: str, data: List[Dict]) -> bool:
        """保存股票历史数据"""
        try:
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    
                    for item in data:
                        cursor.execute('''
                            INSERT OR REPLACE INTO stock_data
                            (symbol, date, open_price, high_price, low_price, 
                             close_price, volume, amount, change_pct, timestamp)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ''', (
                            symbol,
                            item.get('date'),
                            float(item.get('open', 0)),
                            float(item.get('high', 0)),
                            float(item.get('low', 0)),
                            float(item.get('close', 0)),
                            int(item.get('volume', 0)),
                            float(item.get('amount', 0)),
                            float(item.get('pctChg', 0)),
                            time.time()
                        ))
                    
                    conn.commit()
            return True
            
        except Exception as e:
            print(f"保存股票数据失败: {e}")
            return False
    
    def get_stock_data(self, symbol: str, days: int = 60) -> List[Dict]:
        """获取股票历史数据"""
        try:
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        SELECT date, open_price, high_price, low_price, 
                               close_price, volume, amount, change_pct
                        FROM stock_data 
                        WHERE symbol = ?
                        ORDER BY date DESC
                        LIMIT ?
                    ''', (symbol, days))
                    
                    results = cursor.fetchall()
                    
                    data = []
                    for row in results:
                        data.append({
                            'date': row[0],
                            'open': row[1],
                            'high': row[2],
                            'low': row[3],
                            'close': row[4],
                            'volume': row[5],
                            'amount': row[6],
                            'pctChg': row[7]
                        })
                    
                    return data
                    
        except Exception as e:
            print(f"获取股票数据失败: {e}")
            return []
    
    def save_user_config(self, key: str, value: Any) -> bool:
        """保存用户配置"""
        try:
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT OR REPLACE INTO user_config (key, value, timestamp)
                        VALUES (?, ?, ?)
                    ''', (key, json.dumps(value), time.time()))
                    conn.commit()
            return True
            
        except Exception as e:
            print(f"保存用户配置失败: {e}")
            return False
    
    def get_user_config(self, key: str, default=None) -> Any:
        """获取用户配置"""
        try:
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('SELECT value FROM user_config WHERE key = ?', (key,))
                    result = cursor.fetchone()
                    
                    if result:
                        return json.loads(result[0])
                    else:
                        return default
                        
        except Exception as e:
            print(f"获取用户配置失败: {e}")
            return default
    
    def get_cache_stats(self) -> Dict:
        """获取缓存统计信息"""
        try:
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    
                    # 缓存项数量
                    cursor.execute('SELECT COUNT(*) FROM cache')
                    cache_count = cursor.fetchone()[0]
                    
                    # 股票数据数量
                    cursor.execute('SELECT COUNT(*) FROM stock_data')
                    stock_data_count = cursor.fetchone()[0]
                    
                    # 数据库大小
                    db_size = os.path.getsize(db_path)
                    
                    return {
                        'cache_count': cache_count,
                        'stock_data_count': stock_data_count,
                        'memory_cache_count': len(self.memory_cache),
                        'db_size_mb': round(db_size / 1024 / 1024, 2),
                        'data_dir': self.get_data_dir()
                    }
                    
        except Exception as e:
            print(f"获取缓存统计失败: {e}")
            return {}
    
    def clear_all_cache(self) -> bool:
        """清空所有缓存"""
        try:
            # 清空内存缓存
            self.memory_cache.clear()
            
            # 清空数据库缓存
            db_path = os.path.join(self.get_data_dir(), 'cache.db')
            with self.db_lock:
                with sqlite3.connect(db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM cache')
                    cursor.execute('DELETE FROM stock_data')
                    cursor.execute('DELETE FROM stock_list')
                    conn.commit()
            
            return True
            
        except Exception as e:
            print(f"清空缓存失败: {e}")
            return False
    
    def is_network_available(self) -> bool:
        """检查网络连接状态"""
        try:
            import urllib.request
            urllib.request.urlopen('http://www.baidu.com', timeout=5)
            return True
        except:
            return False
    
    def get_cache_key(self, prefix: str, **kwargs) -> str:
        """生成缓存键"""
        import hashlib
        
        # 将参数排序并序列化
        sorted_params = sorted(kwargs.items())
        params_str = json.dumps(sorted_params, sort_keys=True)
        
        # 生成哈希
        hash_obj = hashlib.md5(params_str.encode('utf-8'))
        hash_str = hash_obj.hexdigest()[:8]
        
        return f"{prefix}_{hash_str}"

# 全局数据管理器实例
_data_manager = None

def get_data_manager() -> AndroidDataManager:
    """获取全局数据管理器实例"""
    global _data_manager
    if _data_manager is None:
        _data_manager = AndroidDataManager()
    return _data_manager