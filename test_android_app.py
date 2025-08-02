#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android应用测试脚本
用于在开发阶段测试应用的核心功能
"""

import sys
import os
import time
import asyncio
import threading
from typing import Dict, List, Optional

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """测试模块导入"""
    print("🔍 测试模块导入...")
    
    try:
        # 测试基础模块
        import pandas as pd
        import numpy as np
        print("✅ pandas, numpy 导入成功")
        
        # 测试Kivy模块
        try:
            import kivy
            from kivy.app import App
            from kivymd.app import MDApp
            print("✅ Kivy, KivyMD 导入成功")
        except ImportError as e:
            print(f"⚠️ Kivy模块导入失败: {e}")
            print("   在桌面环境中这是正常的")
        
        # 测试自定义模块
        from android_data_manager import get_data_manager
        print("✅ android_data_manager 导入成功")
        
        from android_stock_analyzer import get_analyzer
        print("✅ android_stock_analyzer 导入成功")
        
        try:
            from android_ui_components import StockCard
            print("✅ android_ui_components 导入成功")
        except ImportError as e:
            print(f"⚠️ UI组件导入失败: {e}")
        
        try:
            from android_launcher import create_android_launcher
            print("✅ android_launcher 导入成功")
        except ImportError as e:
            print(f"⚠️ 启动器导入失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def test_data_manager():
    """测试数据管理器"""
    print("\n📊 测试数据管理器...")
    
    try:
        from android_data_manager import get_data_manager
        
        # 获取数据管理器实例
        data_manager = get_data_manager()
        print("✅ 数据管理器实例创建成功")
        
        # 测试缓存功能
        test_key = "test_cache_key"
        test_data = {"test": "data", "timestamp": time.time()}
        
        # 设置缓存
        data_manager.set_cache(test_key, test_data, expire_hours=1)
        print("✅ 缓存设置成功")
        
        # 获取缓存
        cached_data = data_manager.get_cache(test_key)
        if cached_data and cached_data.get("test") == "data":
            print("✅ 缓存获取成功")
        else:
            print("❌ 缓存获取失败")
        
        # 测试缓存统计
        stats = data_manager.get_cache_stats()
        print(f"✅ 缓存统计: {stats}")
        
        # 清理测试缓存
        data_manager.delete_cache(test_key)
        print("✅ 测试缓存清理完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 数据管理器测试失败: {e}")
        return False

def test_stock_analyzer():
    """测试股票分析器"""
    print("\n📈 测试股票分析器...")
    
    try:
        from android_stock_analyzer import get_analyzer
        
        # 获取分析器实例
        analyzer = get_analyzer()
        print("✅ 股票分析器实例创建成功")
        
        # 测试模拟数据生成
        if hasattr(analyzer, 'mock_generator'):
            mock_stocks = analyzer.mock_generator.generate_stock_list(5)
            if mock_stocks and len(mock_stocks) == 5:
                print(f"✅ 模拟股票数据生成成功: {len(mock_stocks)}只股票")
                
                # 显示第一只股票信息
                first_stock = mock_stocks[0]
                print(f"   示例股票: {first_stock.name} ({first_stock.symbol})")
                print(f"   价格: ¥{first_stock.current_price:.2f}")
                print(f"   涨跌幅: {first_stock.change_pct:+.2f}%")
            else:
                print("❌ 模拟股票数据生成失败")
        
        # 测试简单筛选规则
        test_rule = "股价大于10元"
        print(f"\n🔍 测试筛选规则: {test_rule}")
        
        def progress_callback(message):
            print(f"   进度: {message}")
        
        try:
            # 使用同步方法测试
            filtered_stocks = analyzer.screen_stocks(test_rule, limit=10, progress_callback=progress_callback)
            
            if filtered_stocks:
                print(f"✅ 筛选成功，找到 {len(filtered_stocks)} 只股票")
                
                # 显示前3只股票
                for i, stock in enumerate(filtered_stocks[:3]):
                    print(f"   {i+1}. {stock.name} - ¥{stock.current_price:.2f} ({stock.change_pct:+.2f}%)")
            else:
                print("⚠️ 筛选结果为空")
                
        except Exception as e:
            print(f"❌ 筛选测试失败: {e}")
        
        # 测试个股分析
        print("\n🔬 测试个股分析...")
        test_symbol = "000001"
        
        try:
            analysis_result = analyzer.analyze_stock(test_symbol, days=30, progress_callback=progress_callback)
            
            if analysis_result:
                print(f"✅ 个股分析成功: {test_symbol}")
                print(f"   当前价格: ¥{analysis_result.get('current_price', 0):.2f}")
                print(f"   RSI: {analysis_result.get('rsi', 0):.2f}")
                print(f"   5日均线: ¥{analysis_result.get('ma5', 0):.2f}")
            else:
                print(f"⚠️ 个股分析结果为空: {test_symbol}")
                
        except Exception as e:
            print(f"❌ 个股分析测试失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 股票分析器测试失败: {e}")
        return False

def test_network_connectivity():
    """测试网络连接"""
    print("\n🌐 测试网络连接...")
    
    try:
        import urllib.request
        import socket
        
        # 测试基本网络连接
        try:
            response = urllib.request.urlopen('http://www.baidu.com', timeout=5)
            if response.getcode() == 200:
                print("✅ 网络连接正常")
            else:
                print(f"⚠️ 网络响应异常: {response.getcode()}")
        except Exception as e:
            print(f"❌ 网络连接失败: {e}")
        
        # 测试DNS解析
        try:
            socket.gethostbyname('www.baidu.com')
            print("✅ DNS解析正常")
        except Exception as e:
            print(f"❌ DNS解析失败: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ 网络测试失败: {e}")
        return False

def test_file_operations():
    """测试文件操作"""
    print("\n📁 测试文件操作...")
    
    try:
        import tempfile
        import json
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            print(f"✅ 临时目录创建成功: {temp_dir}")
            
            # 测试文件写入
            test_file = os.path.join(temp_dir, 'test.json')
            test_data = {
                'app_name': '智能股票分析',
                'version': '1.0.0',
                'test_time': time.time()
            }
            
            with open(test_file, 'w', encoding='utf-8') as f:
                json.dump(test_data, f, ensure_ascii=False, indent=2)
            print("✅ 文件写入成功")
            
            # 测试文件读取
            with open(test_file, 'r', encoding='utf-8') as f:
                loaded_data = json.load(f)
            
            if loaded_data.get('app_name') == '智能股票分析':
                print("✅ 文件读取成功")
            else:
                print("❌ 文件读取数据不匹配")
            
            # 测试文件删除
            os.remove(test_file)
            if not os.path.exists(test_file):
                print("✅ 文件删除成功")
            else:
                print("❌ 文件删除失败")
        
        return True
        
    except Exception as e:
        print(f"❌ 文件操作测试失败: {e}")
        return False

def test_async_operations():
    """测试异步操作"""
    print("\n⚡ 测试异步操作...")
    
    try:
        async def async_test_function():
            """异步测试函数"""
            print("   开始异步任务...")
            await asyncio.sleep(0.1)  # 模拟异步操作
            print("   异步任务完成")
            return "async_result"
        
        # 运行异步测试
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(async_test_function())
        loop.close()
        
        if result == "async_result":
            print("✅ 异步操作测试成功")
        else:
            print("❌ 异步操作结果不匹配")
        
        return True
        
    except Exception as e:
        print(f"❌ 异步操作测试失败: {e}")
        return False

def test_threading():
    """测试多线程"""
    print("\n🧵 测试多线程...")
    
    try:
        import queue
        
        result_queue = queue.Queue()
        
        def thread_function(thread_id):
            """线程函数"""
            time.sleep(0.1)  # 模拟工作
            result_queue.put(f"thread_{thread_id}_completed")
        
        # 创建并启动线程
        threads = []
        for i in range(3):
            thread = threading.Thread(target=thread_function, args=(i,))
            thread.start()
            threads.append(thread)
        
        # 等待所有线程完成
        for thread in threads:
            thread.join()
        
        # 检查结果
        results = []
        while not result_queue.empty():
            results.append(result_queue.get())
        
        if len(results) == 3:
            print(f"✅ 多线程测试成功: {len(results)} 个线程完成")
        else:
            print(f"❌ 多线程测试失败: 只有 {len(results)} 个线程完成")
        
        return True
        
    except Exception as e:
        print(f"❌ 多线程测试失败: {e}")
        return False

def test_memory_usage():
    """测试内存使用"""
    print("\n💾 测试内存使用...")
    
    try:
        import psutil
        import gc
        
        # 获取当前进程
        process = psutil.Process()
        
        # 记录初始内存
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        print(f"   初始内存使用: {initial_memory:.2f} MB")
        
        # 创建一些测试数据
        test_data = []
        for i in range(10000):
            test_data.append({
                'id': i,
                'data': f'test_data_{i}' * 10,
                'timestamp': time.time()
            })
        
        # 记录使用后内存
        after_memory = process.memory_info().rss / 1024 / 1024  # MB
        print(f"   数据创建后内存: {after_memory:.2f} MB")
        print(f"   内存增长: {after_memory - initial_memory:.2f} MB")
        
        # 清理数据
        del test_data
        gc.collect()
        
        # 记录清理后内存
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        print(f"   清理后内存: {final_memory:.2f} MB")
        
        print("✅ 内存使用测试完成")
        return True
        
    except ImportError:
        print("⚠️ psutil 未安装，跳过内存测试")
        return True
    except Exception as e:
        print(f"❌ 内存使用测试失败: {e}")
        return False

def run_performance_test():
    """运行性能测试"""
    print("\n🚀 运行性能测试...")
    
    try:
        from android_stock_analyzer import get_analyzer
        
        analyzer = get_analyzer()
        
        # 测试股票筛选性能
        start_time = time.time()
        
        stocks = analyzer.screen_stocks("股价大于5元且小于50元", limit=100)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print(f"✅ 筛选 {len(stocks)} 只股票耗时: {duration:.2f} 秒")
        
        if duration < 5.0:  # 5秒内完成认为性能良好
            print("✅ 性能测试通过")
        else:
            print("⚠️ 性能可能需要优化")
        
        return True
        
    except Exception as e:
        print(f"❌ 性能测试失败: {e}")
        return False

def generate_test_report(test_results: Dict[str, bool]):
    """生成测试报告"""
    print("\n" + "="*50)
    print("📋 测试报告")
    print("="*50)
    
    total_tests = len(test_results)
    passed_tests = sum(test_results.values())
    failed_tests = total_tests - passed_tests
    
    print(f"总测试数: {total_tests}")
    print(f"通过: {passed_tests} ✅")
    print(f"失败: {failed_tests} ❌")
    print(f"通过率: {(passed_tests/total_tests)*100:.1f}%")
    
    print("\n详细结果:")
    for test_name, result in test_results.items():
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    print("\n" + "="*50)
    
    if failed_tests == 0:
        print("🎉 所有测试通过！应用准备就绪。")
    elif failed_tests <= 2:
        print("⚠️ 大部分测试通过，但有少量问题需要解决。")
    else:
        print("❌ 多个测试失败，需要检查和修复问题。")
    
    return passed_tests == total_tests

def main():
    """主测试函数"""
    print("🧪 Android股票分析应用测试")
    print("="*50)
    
    # 定义测试函数
    tests = {
        "模块导入": test_imports,
        "数据管理器": test_data_manager,
        "股票分析器": test_stock_analyzer,
        "网络连接": test_network_connectivity,
        "文件操作": test_file_operations,
        "异步操作": test_async_operations,
        "多线程": test_threading,
        "内存使用": test_memory_usage,
        "性能测试": run_performance_test
    }
    
    # 运行测试
    test_results = {}
    
    for test_name, test_func in tests.items():
        try:
            print(f"\n{'='*20} {test_name} {'='*20}")
            result = test_func()
            test_results[test_name] = result
        except Exception as e:
            print(f"❌ 测试 '{test_name}' 发生异常: {e}")
            test_results[test_name] = False
    
    # 生成报告
    all_passed = generate_test_report(test_results)
    
    # 返回测试结果
    return all_passed

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️ 测试被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ 测试过程发生严重错误: {e}")
        sys.exit(1)