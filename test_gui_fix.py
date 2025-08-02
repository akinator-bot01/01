#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试GUI修复后的字段名映射问题
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import StockAnalyzer
import pandas as pd

def test_field_mapping():
    """测试字段名映射修复"""
    print("=== 测试GUI字段名映射修复 ===")
    
    try:
        # 初始化分析器
        analyzer = StockAnalyzer()
        print("✅ 分析器初始化成功")
        
        # 测试获取历史数据
        print("\n📊 测试历史数据获取...")
        test_symbols = ['000001', '000002', '600000']
        
        for symbol in test_symbols:
            try:
                stock_data = analyzer.analyze_stock(symbol, days=30)
                if stock_data and not stock_data.historical_data.empty:
                    hist_data = stock_data.historical_data
                    print(f"✅ {symbol} ({stock_data.name}): 获取到 {len(hist_data)} 条历史数据")
                    
                    # 检查字段名
                    print(f"   字段名: {list(hist_data.columns)}")
                    
                    # 测试字段访问
                    if 'date' in hist_data.columns:
                        print(f"   ✅ 包含 'date' 字段")
                    if 'close' in hist_data.columns:
                        print(f"   ✅ 包含 'close' 字段")
                        close_prices = pd.to_numeric(hist_data['close'], errors='coerce')
                        if not close_prices.empty and not close_prices.isna().all():
                            print(f"   ✅ 收盘价数据正常: 最新价 {close_prices.iloc[-1]}")
                        else:
                            print(f"   ⚠️ 收盘价数据异常")
                    
                    # 测试技术指标
                    if stock_data.technical_indicators:
                        print(f"   ✅ 技术指标: {list(stock_data.technical_indicators.keys())}")
                    
                    print()
                    break  # 只测试第一个成功的股票
                else:
                    print(f"⚠️ {symbol}: 未获取到数据")
                    
            except Exception as e:
                print(f"❌ {symbol}: 测试失败 - {e}")
        
        print("\n🎯 字段名映射测试完成")
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 清理资源
        try:
            if 'analyzer' in locals():
                del analyzer
        except:
            pass

if __name__ == "__main__":
    test_field_mapping()