#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试只使用BaoStock数据源的股票分析系统
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import StockAnalyzer, BaoStockProvider
import pandas as pd

def test_baostock_only():
    """测试只使用BaoStock数据源"""
    print("=== 测试只使用BaoStock数据源 ===")
    
    # 1. 测试BaoStockProvider直接使用
    print("\n1. 测试BaoStockProvider")
    provider = BaoStockProvider()
    
    # 测试获取股票列表
    print("获取股票列表...")
    stock_list = provider.get_stock_list()
    if not stock_list.empty:
        print(f"✅ 成功获取 {len(stock_list)} 只股票")
        print(f"前5只股票: {stock_list.head()['代码'].tolist() if '代码' in stock_list.columns else '无代码列'}")
    else:
        print("❌ 获取股票列表失败")
    
    # 测试获取实时数据
    print("\n获取实时数据...")
    realtime_data = provider.get_realtime_data([])
    if not realtime_data.empty:
        print(f"✅ 成功获取 {len(realtime_data)} 只股票实时数据")
        print(f"数据列: {list(realtime_data.columns)}")
    else:
        print("❌ 获取实时数据失败")
    
    # 测试获取历史数据
    print("\n获取历史数据...")
    test_symbol = "000001"
    hist_data = provider.get_historical_data(test_symbol, "20240101", "20240131")
    if not hist_data.empty:
        print(f"✅ 成功获取 {test_symbol} 历史数据，共 {len(hist_data)} 条记录")
        print(f"数据列: {list(hist_data.columns)}")
    else:
        print(f"❌ 获取 {test_symbol} 历史数据失败")
    
    # 2. 测试StockAnalyzer
    print("\n\n2. 测试StockAnalyzer")
    analyzer = StockAnalyzer()
    
    # 测试单股分析
    print(f"\n分析股票 {test_symbol}...")
    try:
        stock_data = analyzer.analyze_stock(test_symbol, days=30)
        if stock_data:
            print(f"✅ 成功分析股票 {test_symbol}")
            print(f"股票名称: {stock_data.name}")
            print(f"当前价格: {stock_data.current_price}元")
            print(f"涨跌幅: {stock_data.change_pct}%")
            print(f"成交量: {stock_data.volume}")
            print(f"市值: {stock_data.market_cap/100000000:.2f}亿元")
        else:
            print(f"❌ 分析股票 {test_symbol} 失败")
    except Exception as e:
        print(f"❌ 分析股票异常: {e}")
    
    # 测试股票筛选
    print("\n\n3. 测试股票筛选")
    test_rules = [
        "涨幅大于5%",
        "股价大于10元",
        "市值大于100亿"
    ]
    
    for rule in test_rules:
        print(f"\n测试规则: {rule}")
        try:
            stocks = analyzer.screen_stocks_by_rule(rule, limit=5)
            if stocks:
                print(f"✅ 找到 {len(stocks)} 只符合条件的股票")
                for stock in stocks[:3]:  # 只显示前3只
                    print(f"  - {stock.symbol} {stock.name}: {stock.current_price}元 ({stock.change_pct}%)")
            else:
                print(f"❌ 未找到符合条件的股票")
        except Exception as e:
            print(f"❌ 筛选异常: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_baostock_only()