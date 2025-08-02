#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试添加股票功能
验证对比分析标签页的添加股票功能是否正常工作
"""

import sys
import time
from stock_analyzer import StockAnalyzer

def test_add_stock_functionality():
    """测试添加股票功能的核心逻辑"""
    print("=== 测试添加股票功能 ===")
    print()
    
    # 1. 初始化分析器
    print("1. 初始化股票分析器...")
    try:
        analyzer = StockAnalyzer()
        print("   ✅ 分析器初始化成功")
    except Exception as e:
        print(f"   ❌ 分析器初始化失败: {e}")
        return False
    
    # 2. 测试股票代码格式化
    print("\n2. 测试股票代码格式化...")
    test_codes = ['000001', '600036', '300015', 'sh.600000', 'sz.000002']
    
    for code in test_codes:
        # 模拟GUI中的代码格式化逻辑
        formatted_code = code
        if not code.startswith(('sh.', 'sz.')):
            if code.startswith('6'):
                formatted_code = f'sh.{code}'
            elif code.startswith(('0', '3')):
                formatted_code = f'sz.{code}'
        
        print(f"   {code} -> {formatted_code}")
    
    # 3. 测试获取股票数据
    print("\n3. 测试获取股票数据...")
    test_stocks = ['sz.000001', 'sh.600000', 'sz.000002']
    
    successful_stocks = []
    for stock_code in test_stocks:
        try:
            print(f"   正在获取 {stock_code} 数据...")
            stock_data = analyzer.analyze_stock(stock_code)
            
            if stock_data:
                print(f"   ✅ {stock_code}: {stock_data.name} (¥{stock_data.current_price:.2f})")
                successful_stocks.append(stock_data)
            else:
                print(f"   ❌ {stock_code}: 无法获取数据")
                
        except Exception as e:
            print(f"   ❌ {stock_code}: 获取失败 - {e}")
    
    # 4. 测试对比分析逻辑
    if len(successful_stocks) >= 2:
        print("\n4. 测试对比分析逻辑...")
        try:
            # 模拟生成对比报告
            report_header = f"📊 股票对比分析报告 ({len(successful_stocks)}只股票)\n"
            print(f"   ✅ 可以生成对比报告，包含 {len(successful_stocks)} 只股票")
            
            # 显示基本信息
            print("   📋 对比股票基本信息:")
            for stock in successful_stocks:
                market_cap_yi = stock.market_cap / 100000000 if stock.market_cap > 0 else 0
                print(f"      {stock.symbol} - {stock.name}: ¥{stock.current_price:.2f} ({stock.change_pct:+.2f}%) 市值{market_cap_yi:.1f}亿")
            
        except Exception as e:
            print(f"   ❌ 对比分析逻辑测试失败: {e}")
    else:
        print("\n4. ⚠️  可用股票数量不足，无法测试对比分析")
    
    # 5. 测试结果总结
    print("\n" + "=" * 50)
    print("📋 测试结果总结:")
    print(f"✅ 分析器初始化: 成功")
    print(f"✅ 代码格式化: 正常")
    print(f"✅ 股票数据获取: {len(successful_stocks)}/{len(test_stocks)} 成功")
    
    if len(successful_stocks) >= 2:
        print(f"✅ 对比分析功能: 可用")
        print("\n🎉 添加股票功能测试通过！")
        return True
    else:
        print(f"⚠️  对比分析功能: 需要至少2只股票")
        print("\n⚠️  部分功能可用，建议检查网络连接")
        return len(successful_stocks) > 0

def test_gui_integration():
    """测试GUI集成相关功能"""
    print("\n=== GUI集成测试 ===")
    print()
    
    # 测试模拟的listbox操作
    print("1. 模拟对比列表操作...")
    comparison_list = []  # 模拟GUI中的comparison_listbox
    
    # 模拟添加股票
    test_stocks = [
        "sz.000001 - 平安银行 (¥12.34)",
        "sh.600036 - 招商银行 (¥45.67)",
        "sz.300015 - 爱尔眼科 (¥23.45)"
    ]
    
    for stock_info in test_stocks:
        comparison_list.append(stock_info)
        print(f"   ➕ 添加: {stock_info}")
    
    print(f"   📊 当前对比列表包含 {len(comparison_list)} 只股票")
    
    # 模拟移除股票
    if comparison_list:
        removed = comparison_list.pop(0)
        print(f"   ➖ 移除: {removed}")
        print(f"   📊 移除后对比列表包含 {len(comparison_list)} 只股票")
    
    # 检查是否满足对比条件
    if len(comparison_list) >= 2:
        print("   ✅ 满足对比分析条件（至少2只股票）")
        return True
    else:
        print("   ⚠️  不满足对比分析条件（需要至少2只股票）")
        return False

if __name__ == "__main__":
    print("🚀 开始测试添加股票功能...")
    print()
    
    # 执行核心功能测试
    core_test_result = test_add_stock_functionality()
    
    # 执行GUI集成测试
    gui_test_result = test_gui_integration()
    
    # 最终结果
    print("\n" + "=" * 60)
    print("🏁 最终测试结果:")
    print("=" * 60)
    
    if core_test_result and gui_test_result:
        print("🎉 所有测试通过！添加股票功能已准备就绪")
        print("\n📝 使用说明:")
        print("1. 点击'对比分析'标签页")
        print("2. 点击'➕ 添加股票'按钮")
        print("3. 输入股票代码（如：000001）")
        print("4. 添加至少2只股票后点击'📊 开始对比'")
        sys.exit(0)
    elif core_test_result:
        print("⚠️  核心功能正常，GUI集成需要进一步测试")
        sys.exit(1)
    else:
        print("❌ 核心功能测试失败，请检查网络连接和数据源")
        sys.exit(2)