#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试股票数据获取修复
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import StockAnalyzer

def test_stock_data_retrieval():
    """测试股票数据获取"""
    print("=== 股票数据获取测试 ===\n")
    
    # 创建分析器
    analyzer = StockAnalyzer()
    
    # 测试不同格式的股票代码
    test_codes = [
        "000001",  # 字符串格式
        "600000",  # 字符串格式
        "000002",  # 字符串格式
    ]
    
    for code in test_codes:
        print(f"\n测试股票代码: {code} (类型: {type(code)})")
        try:
            # 测试历史数据获取
            stock_data = analyzer.analyze_stock(code, days=30)
            
            if stock_data:
                print(f"✅ 成功获取 {stock_data.name}({stock_data.symbol}) 的数据")
                print(f"   当前价格: {stock_data.current_price:.2f} 元")
                print(f"   涨跌幅: {stock_data.change_pct:.2f}%")
                print(f"   历史数据条数: {len(stock_data.historical_data)}")
            else:
                print(f"❌ 无法获取股票 {code} 的数据")
                
        except Exception as e:
            print(f"❌ 获取股票 {code} 数据时发生错误: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_stock_data_retrieval()