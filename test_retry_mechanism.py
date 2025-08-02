#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试BaoStock重试机制
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import BaoStockProvider
import time

def test_retry_mechanism():
    """测试重试机制"""
    print("=== 测试BaoStock重试机制 ===")
    
    # 创建数据提供者
    provider = BaoStockProvider()
    
    try:
        # 测试获取历史数据（可能遇到网络错误的股票）
        print("\n1. 测试历史数据获取（包含可能出错的股票）...")
        test_symbols = ['600028', '000001', '000002', '600000', '600036']
        
        for symbol in test_symbols:
            print(f"\n正在测试股票: {symbol}")
            start_time = time.time()
            
            hist_data = provider.get_historical_data(
                symbol, 
                '2024-07-01', 
                '2024-07-31'
            )
            
            end_time = time.time()
            
            if not hist_data.empty:
                print(f"✅ 成功获取 {len(hist_data)} 条历史数据，耗时: {end_time - start_time:.2f}秒")
            else:
                print(f"❌ 未能获取历史数据，耗时: {end_time - start_time:.2f}秒")
            
            # 短暂休息避免请求过于频繁
            time.sleep(0.5)
        
        print("\n2. 测试股票列表获取...")
        start_time = time.time()
        stock_list = provider.get_stock_list()
        end_time = time.time()
        
        if not stock_list.empty:
            print(f"✅ 成功获取股票列表: {len(stock_list)} 只股票，耗时: {end_time - start_time:.2f}秒")
        else:
            print(f"❌ 未能获取股票列表，耗时: {end_time - start_time:.2f}秒")
        
        print("\n3. 测试实时数据获取...")
        start_time = time.time()
        realtime_data = provider.get_realtime_data(['000001', '600000'])
        end_time = time.time()
        
        if not realtime_data.empty:
            print(f"✅ 成功获取实时数据: {len(realtime_data)} 条记录，耗时: {end_time - start_time:.2f}秒")
        else:
            print(f"❌ 未能获取实时数据，耗时: {end_time - start_time:.2f}秒")
            
    except Exception as e:
        print(f"测试过程中出现异常: {e}")
    
    finally:
        # 清理资源
        del provider
        print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_retry_mechanism()