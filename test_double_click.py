#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试GUI双击功能的脚本
"""

import tkinter as tk
from tkinter import ttk
import threading
import time
from enhanced_gui import EnhancedStockGUI
from stock_analyzer import StockAnalyzer

def test_double_click_functionality():
    """测试双击功能"""
    print("=== 双击功能测试 ===")
    
    # 创建GUI实例
    root = tk.Tk()
    gui = EnhancedStockGUI(root)
    
    # 添加一些测试股票到结果列表
    test_stocks = [
        ('000001', '平安银行', '12.50', '2.5%', '100亿', '8.5', '1.2'),
        ('000002', '万科A', '18.30', '-1.2%', '200亿', '12.3', '0.9'),
        ('600000', '浦发银行', '9.80', '1.8%', '300亿', '6.2', '0.8')
    ]
    
    # 清空现有数据
    for item in gui.result_tree.get_children():
        gui.result_tree.delete(item)
    
    # 添加测试数据
    for stock in test_stocks:
        gui.result_tree.insert('', 'end', values=stock)
    
    print(f"已添加 {len(test_stocks)} 只测试股票")
    
    # 测试双击事件绑定
    bindings = gui.result_tree.bind()
    double_click_bound = '<Double-1>' in bindings
    print(f"双击事件绑定状态: {'已绑定' if double_click_bound else '未绑定'}")
    
    if double_click_bound:
        print(f"双击事件处理函数: {bindings['<Double-1>']}")
    
    # 测试方法存在性
    methods_to_check = [
        'on_stock_double_click',
        'analyze_single_stock', 
        'update_stock_chart',
        'update_analysis_text'
    ]
    
    for method_name in methods_to_check:
        if hasattr(gui, method_name):
            method = getattr(gui, method_name)
            print(f"✓ 方法 {method_name} 存在且可调用: {callable(method)}")
        else:
            print(f"✗ 方法 {method_name} 不存在")
    
    # 测试分析器
    if hasattr(gui, 'analyzer'):
        analyzer = gui.analyzer
        print(f"✓ 分析器存在: {type(analyzer).__name__}")
        
        # 测试analyze_stock方法
        if hasattr(analyzer, 'analyze_stock'):
            print("✓ analyze_stock方法存在")
        else:
            print("✗ analyze_stock方法不存在")
    else:
        print("✗ 分析器不存在")
    
    # 模拟双击事件
    def simulate_double_click():
        print("\n=== 模拟双击测试 ===")
        
        # 选择第一个项目
        items = gui.result_tree.get_children()
        if items:
            first_item = items[0]
            gui.result_tree.selection_set(first_item)
            gui.result_tree.focus(first_item)
            
            # 获取股票代码
            values = gui.result_tree.item(first_item, 'values')
            stock_code = values[0] if values else ''
            print(f"选中股票: {stock_code}")
            
            # 创建模拟事件
            class MockEvent:
                def __init__(self):
                    self.widget = gui.result_tree
            
            mock_event = MockEvent()
            
            try:
                # 调用双击处理函数
                print("调用双击处理函数...")
                gui.on_stock_double_click(mock_event)
                print("双击处理函数调用成功")
            except Exception as e:
                print(f"双击处理函数调用失败: {e}")
                import traceback
                traceback.print_exc()
        else:
            print("没有可选择的股票项目")
    
    # 延迟执行模拟双击
    root.after(1000, simulate_double_click)
    
    # 设置窗口关闭事件
    def on_closing():
        print("\n测试完成，关闭窗口")
        root.quit()
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # 显示窗口
    print("\n请观察GUI窗口，测试将在1秒后自动执行双击模拟")
    print("如果看到图表更新或分析文本更新，说明双击功能正常")
    print("关闭窗口以结束测试")
    
    # 设置5秒后自动关闭
    root.after(5000, on_closing)
    
    root.mainloop()

if __name__ == "__main__":
    test_double_click_functionality()