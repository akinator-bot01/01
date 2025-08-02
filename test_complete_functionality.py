#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整功能测试脚本 - 测试GUI的所有核心功能
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
from enhanced_gui import EnhancedStockGUI
from stock_analyzer import StockAnalyzer, StockData
import pandas as pd

def create_mock_stock_data(symbol, name):
    """创建模拟股票数据"""
    # 创建模拟历史数据
    dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
    hist_data = pd.DataFrame({
        '日期': dates.strftime('%Y-%m-%d'),
        '开盘': [10.0 + i * 0.1 for i in range(30)],
        '收盘': [10.1 + i * 0.1 for i in range(30)],
        '最高': [10.2 + i * 0.1 for i in range(30)],
        '最低': [9.9 + i * 0.1 for i in range(30)],
        '成交量': [1000000 for _ in range(30)]
    })
    
    # 创建模拟技术指标
    close_prices = pd.Series([10.1 + i * 0.1 for i in range(30)])
    technical_indicators = {
        'ma5': close_prices.rolling(5).mean(),
        'ma20': close_prices.rolling(20).mean(),
        'rsi': pd.Series([50.0 for _ in range(30)]),
        'macd': {
            'macd': pd.Series([0.1 for _ in range(30)]),
            'signal': pd.Series([0.05 for _ in range(30)]),
            'histogram': pd.Series([0.05 for _ in range(30)])
        }
    }
    
    return StockData(
        symbol=symbol,
        name=name,
        current_price=13.0,
        change_pct=2.5,
        volume=1500000,
        market_cap=10000000000,
        pe_ratio=15.5,
        pb_ratio=1.2,
        historical_data=hist_data,
        technical_indicators=technical_indicators
    )

def test_complete_functionality():
    """完整功能测试"""
    print("=== 完整功能测试开始 ===")
    
    # 创建GUI实例
    root = tk.Tk()
    gui = EnhancedStockGUI(root)
    
    # 在主循环启动后进行测试
    def run_tests_after_init():
        """在GUI初始化后运行测试"""
        # 等待初始化完成
        def wait_for_initialization():
            max_wait = 10  # 最多等待10秒
            wait_count = 0
            while gui.analyzer is None and wait_count < max_wait:
                time.sleep(0.5)
                wait_count += 0.5
                root.update()
            
            if gui.analyzer is None:
                print("❌ 分析器初始化失败")
                return False
            else:
                print("✅ 分析器初始化成功")
                return True
        
        # 等待初始化
        if not wait_for_initialization():
            print("初始化失败，退出测试")
            root.after(2000, lambda: root.quit())
            return
        
        # 测试1: 添加测试股票数据
        print("\n=== 测试1: 添加测试股票数据 ===")
        test_stocks = [
            ('000001', '平安银行', '12.50', '2.5%', '100万', '100.00', '8.5', '1.2', '0.85', '90%'),
            ('000002', '万科A', '18.30', '-1.2%', '200万', '200.00', '12.3', '0.9', '0.90', '85%'),
            ('600000', '浦发银行', '9.80', '1.8%', '300万', '300.00', '6.2', '0.8', '0.88', '92%')
        ]
        
        # 清空现有数据并添加测试数据
        for item in gui.result_tree.get_children():
            gui.result_tree.delete(item)
        
        for stock in test_stocks:
            gui.result_tree.insert('', 'end', values=stock)
        
        print(f"✅ 已添加 {len(test_stocks)} 只测试股票")
        
        # 测试2: 检查双击事件绑定
        print("\n=== 测试2: 检查双击事件绑定 ===")
        try:
            # 尝试获取双击事件的绑定函数
            binding_func = gui.result_tree.bind('<Double-1>')
            double_click_bound = binding_func is not None and binding_func != ''
            print(f"双击事件绑定状态: {'✅ 已绑定' if double_click_bound else '❌ 未绑定'}")
            if double_click_bound:
                print(f"绑定的函数: {binding_func}")
        except Exception as e:
            print(f"检查双击事件绑定时出错: {e}")
            double_click_bound = False
        
        # 测试3: 检查关键方法存在性
        print("\n=== 测试3: 检查关键方法 ===")
        methods_to_check = [
            'on_stock_double_click',
            'analyze_single_stock', 
            'update_stock_chart',
            'update_analysis_text',
            'generate_stock_report'
        ]
        
        all_methods_exist = True
        for method_name in methods_to_check:
            if hasattr(gui, method_name) and callable(getattr(gui, method_name)):
                print(f"✅ 方法 {method_name} 存在")
            else:
                print(f"❌ 方法 {method_name} 不存在或不可调用")
                all_methods_exist = False
        
        # 测试4: 检查图表组件
        print("\n=== 测试4: 检查图表组件 ===")
        chart_components = ['fig', 'canvas', 'notebook']
        chart_ready = True
        
        for component in chart_components:
            if hasattr(gui, component):
                print(f"✅ 图表组件 {component} 存在")
            else:
                print(f"❌ 图表组件 {component} 不存在")
                chart_ready = False
        
        # 测试5: 模拟双击功能
        print("\n=== 测试5: 模拟双击功能 ===")
        
        def simulate_double_click_with_mock_data():
            """使用模拟数据测试双击功能"""
            try:
                # 选择第一个股票
                items = gui.result_tree.get_children()
                if not items:
                    print("❌ 没有可选择的股票")
                    return False
                
                first_item = items[0]
                gui.result_tree.selection_set(first_item)
                gui.result_tree.focus(first_item)
                
                # 获取股票信息
                values = gui.result_tree.item(first_item, 'values')
                stock_code = values[0]
                stock_name = values[1]
                print(f"选中股票: {stock_code} - {stock_name}")
                
                # 创建模拟股票数据
                mock_stock_data = create_mock_stock_data(stock_code, stock_name)
                
                # 直接调用更新方法测试
                print("测试图表更新...")
                gui.update_stock_chart(mock_stock_data)
                print("✅ 图表更新成功")
                
                print("测试分析文本更新...")
                gui.update_analysis_text(mock_stock_data)
                print("✅ 分析文本更新成功")
                
                # 测试双击事件处理
                print("测试双击事件处理...")
                class MockEvent:
                    def __init__(self):
                        self.widget = gui.result_tree
                
                mock_event = MockEvent()
                
                # 临时替换analyze_stock方法以返回模拟数据
                original_analyze_stock = gui.analyzer.analyze_stock
                gui.analyzer.analyze_stock = lambda code, days=60: mock_stock_data
                
                try:
                    gui.on_stock_double_click(mock_event)
                    print("✅ 双击事件处理成功")
                    return True
                finally:
                    # 恢复原方法
                    gui.analyzer.analyze_stock = original_analyze_stock
                    
            except Exception as e:
                print(f"❌ 双击功能测试失败: {e}")
                import traceback
                traceback.print_exc()
                return False
        
        # 执行模拟双击测试
        success = simulate_double_click_with_mock_data()
        
        # 显示测试结果
        print("\n=== 测试结果汇总 ===")
        print(f"分析器初始化: {'✅' if gui.analyzer else '❌'}")
        print(f"双击事件绑定: {'✅' if double_click_bound else '❌'}")
        print(f"关键方法完整: {'✅' if all_methods_exist else '❌'}")
        print(f"图表组件就绪: {'✅' if chart_ready else '❌'}")
        print(f"双击功能正常: {'✅' if success else '❌'}")
        
        overall_success = all([gui.analyzer, double_click_bound, all_methods_exist, chart_ready, success])
        print(f"\n总体测试结果: {'✅ 所有功能正常' if overall_success else '❌ 存在问题需要修复'}")
        
        # 3秒后自动关闭
        root.after(3000, lambda: root.quit())
    
    # 延迟启动测试，确保GUI完全初始化
    root.after(2000, run_tests_after_init)
    
    # 设置窗口关闭事件
    def on_closing():
        print("\n测试完成，关闭窗口")
        root.quit()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    print("\n请观察GUI窗口，测试将自动进行...")
    print("如果看到图表和分析文本更新，说明功能正常")
    
    # 运行GUI
    root.mainloop()

if __name__ == "__main__":
    test_complete_functionality()