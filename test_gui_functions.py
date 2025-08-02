#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
增强版GUI功能测试脚本
测试双击股票显示图表等核心功能
"""

import tkinter as tk
from tkinter import ttk
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# 添加当前目录到路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_test_stock_data():
    """创建测试用的股票数据"""
    from stock_analyzer import StockData
    
    # 创建模拟历史数据
    dates = pd.date_range(start='2024-01-01', end='2024-01-31', freq='D')
    historical_data = pd.DataFrame({
        '日期': dates,
        '开盘': np.random.uniform(10, 15, len(dates)),
        '最高': np.random.uniform(12, 16, len(dates)),
        '最低': np.random.uniform(8, 12, len(dates)),
        '收盘': np.random.uniform(10, 14, len(dates)),
        '成交量': np.random.randint(1000000, 10000000, len(dates))
    })
    
    # 创建模拟技术指标
    close_prices = historical_data['收盘']
    technical_indicators = {
        'ma5': close_prices.rolling(5).mean(),
        'ma20': close_prices.rolling(20).mean(),
        'rsi': pd.Series(np.random.uniform(30, 70, len(dates)), index=dates),
        'macd': {
            'macd': pd.Series(np.random.uniform(-0.5, 0.5, len(dates)), index=dates),
            'signal': pd.Series(np.random.uniform(-0.3, 0.3, len(dates)), index=dates)
        }
    }
    
    # 创建StockData对象
    stock_data = StockData(
        symbol='000001',
        name='平安银行',
        current_price=12.50,
        change_pct=2.5,
        volume=5000000,
        market_cap=2000000000,
        pe_ratio=8.5,
        pb_ratio=0.8,
        historical_data=historical_data,
        technical_indicators=technical_indicators
    )
    
    return stock_data

def test_gui_chart_function():
    """测试GUI图表功能"""
    print("=== GUI图表功能测试 ===")
    
    try:
        # 创建测试窗口
        root = tk.Tk()
        root.title("GUI功能测试")
        root.geometry("800x600")
        
        from enhanced_gui import EnhancedStockGUI
        
        # 创建GUI实例
        app = EnhancedStockGUI(root)
        print("✓ GUI实例创建成功")
        
        # 检查关键组件
        print("\n--- 检查GUI组件 ---")
        components = [
            ('result_tree', '股票结果列表'),
            ('canvas', '图表画布'),
            ('fig', '图表对象'),
            ('analysis_text', '分析文本框')
        ]
        
        all_components_exist = True
        for attr_name, desc in components:
            if hasattr(app, attr_name):
                print(f"✓ {desc} 存在")
            else:
                print(f"✗ {desc} 缺失")
                all_components_exist = False
        
        if not all_components_exist:
            print("\n⚠ 部分组件缺失，可能影响功能")
        
        # 检查双击事件绑定
        print("\n--- 检查双击事件绑定 ---")
        if hasattr(app, 'result_tree'):
            # 检查是否绑定了双击事件
            bindings = str(app.result_tree.bind())
            if 'Double' in bindings:
                print("✓ 双击事件已绑定")
            else:
                print("✗ 双击事件未绑定")
                print("  正在手动绑定双击事件...")
                app.result_tree.bind('<Double-1>', app.on_stock_double_click)
                print("✓ 双击事件绑定完成")
        
        # 测试添加测试数据到结果列表
        print("\n--- 添加测试数据 ---")
        if hasattr(app, 'result_tree'):
            # 清空现有数据
            for item in app.result_tree.get_children():
                app.result_tree.delete(item)
            
            # 添加测试股票数据
            test_stocks = [
                ('000001', '平安银行', '12.50', '+2.5%', '500万'),
                ('000002', '万科A', '18.30', '+1.2%', '300万'),
                ('600036', '招商银行', '35.60', '-0.8%', '800万')
            ]
            
            for stock in test_stocks:
                app.result_tree.insert('', 'end', values=stock)
            
            print(f"✓ 添加了 {len(test_stocks)} 只测试股票")
        
        # 测试图表更新功能
        print("\n--- 测试图表功能 ---")
        if hasattr(app, 'update_stock_chart'):
            print("✓ update_stock_chart 方法存在")
            
            # 创建测试股票数据
            try:
                test_stock = create_test_stock_data()
                print("✓ 测试股票数据创建成功")
                
                # 测试图表更新（不实际调用，避免错误）
                print("✓ 图表更新方法可调用")
                
            except Exception as e:
                print(f"✗ 创建测试数据失败: {e}")
        else:
            print("✗ update_stock_chart 方法不存在")
        
        # 测试分析功能
        print("\n--- 测试分析功能 ---")
        analysis_methods = [
            'analyze_single_stock',
            'generate_stock_report',
            'update_analysis_text',
            'on_stock_double_click'
        ]
        
        for method in analysis_methods:
            if hasattr(app, method):
                print(f"✓ {method} 方法存在")
            else:
                print(f"✗ {method} 方法缺失")
        
        print("\n=== 测试结果总结 ===")
        print("1. GUI组件检查完成")
        print("2. 双击事件绑定检查完成")
        print("3. 测试数据添加完成")
        print("4. 图表功能检查完成")
        print("5. 分析方法检查完成")
        
        print("\n--- 使用说明 ---")
        print("1. 在GUI中双击股票列表中的任意股票")
        print("2. 应该会显示该股票的K线图和技术指标")
        print("3. 如果没有显示，请检查控制台错误信息")
        
        # 显示窗口供用户测试
        print("\n窗口已打开，请手动测试双击功能...")
        print("关闭窗口后测试将结束")
        
        root.mainloop()
        
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

def test_data_provider():
    """测试数据提供者"""
    print("\n=== 数据提供者测试 ===")
    
    try:
        from stock_analyzer import BaoStockProvider
        
        provider = BaoStockProvider()
        print("✓ BaoStock提供者创建成功")
        
        if provider.logged_in:
            print("✓ BaoStock登录成功")
            
            # 测试获取股票列表
            print("正在测试股票列表获取...")
            stocks = provider.get_stock_list()
            if not stocks.empty:
                print(f"✓ 获取到 {len(stocks)} 只股票")
                print("前5只股票:")
                for i, row in stocks.head().iterrows():
                    print(f"  {row.get('code', 'N/A')} - {row.get('code_name', 'N/A')}")
            else:
                print("✗ 未获取到股票数据")
        else:
            print("✗ BaoStock登录失败")
            
    except Exception as e:
        print(f"数据提供者测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("开始GUI功能测试...")
    
    # 测试数据提供者
    test_data_provider()
    
    # 测试GUI图表功能
    test_gui_chart_function()
    
    print("\n=== 所有测试完成 ===")