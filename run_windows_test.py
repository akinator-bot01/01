#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Windows平台股票分析应用测试运行器
在Windows上直接运行和测试Android应用的核心功能
"""

import os
import sys
import asyncio
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
from typing import List, Optional

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from android_stock_analyzer import AndroidStockAnalyzer, AndroidStockData
    from android_data_manager import AndroidDataManager
except ImportError as e:
    print(f"导入Android模块失败: {e}")
    sys.exit(1)

class WindowsStockTestApp:
    """Windows平台股票分析测试应用"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("股票分析Android应用 - Windows测试版")
        self.root.geometry("800x600")
        
        # 初始化分析器
        self.analyzer = AndroidStockAnalyzer()
        self.data_manager = AndroidDataManager()
        
        # 创建界面
        self.create_widgets()
        
        # 当前股票数据
        self.current_stocks = []
        
    def create_widgets(self):
        """创建界面组件"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # 标题
        title_label = ttk.Label(main_frame, text="股票分析Android应用 - Windows测试版", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # 筛选规则输入
        ttk.Label(main_frame, text="筛选规则:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.rule_var = tk.StringVar(value="市值大于100亿")
        rule_entry = ttk.Entry(main_frame, textvariable=self.rule_var, width=40)
        rule_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(5, 0))
        
        # 筛选按钮
        screen_btn = ttk.Button(main_frame, text="筛选股票", command=self.screen_stocks)
        screen_btn.grid(row=1, column=2, pady=5, padx=(5, 0))
        
        # 预设规则按钮
        preset_frame = ttk.Frame(main_frame)
        preset_frame.grid(row=2, column=0, columnspan=3, pady=10, sticky=(tk.W, tk.E))
        
        presets = [
            "市值大于100亿",
            "涨幅大于5%",
            "RSI小于30",
            "价格在10到50之间"
        ]
        
        for i, preset in enumerate(presets):
            btn = ttk.Button(preset_frame, text=preset, 
                           command=lambda p=preset: self.set_preset_rule(p))
            btn.grid(row=0, column=i, padx=5)
        
        # 进度条
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # 结果显示区域
        result_frame = ttk.LabelFrame(main_frame, text="筛选结果", padding="5")
        result_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)
        
        # 创建Treeview显示股票数据
        columns = ('代码', '名称', '价格', '涨跌幅', '市值(亿)', 'RSI', '建议', '评分')
        self.tree = ttk.Treeview(result_frame, columns=columns, show='headings', height=15)
        
        # 设置列标题和宽度
        for col in columns:
            self.tree.heading(col, text=col)
            if col == '代码':
                self.tree.column(col, width=80)
            elif col == '名称':
                self.tree.column(col, width=100)
            elif col in ['价格', '涨跌幅', 'RSI', '评分']:
                self.tree.column(col, width=80)
            elif col == '市值(亿)':
                self.tree.column(col, width=90)
            else:
                self.tree.column(col, width=100)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 双击事件
        self.tree.bind('<Double-1>', self.on_stock_double_click)
        
        # 状态栏
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, relief=tk.SUNKEN)
        status_bar.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 功能按钮框架
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        # 功能按钮
        ttk.Button(btn_frame, text="清空结果", command=self.clear_results).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="导出数据", command=self.export_data).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="缓存统计", command=self.show_cache_stats).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="测试功能", command=self.run_tests).pack(side=tk.LEFT, padx=5)
        
    def set_preset_rule(self, rule):
        """设置预设规则"""
        self.rule_var.set(rule)
        
    def screen_stocks(self):
        """筛选股票"""
        rule_text = self.rule_var.get().strip()
        if not rule_text:
            messagebox.showwarning("警告", "请输入筛选规则")
            return
            
        # 在新线程中执行筛选
        self.progress.start()
        self.status_var.set("正在筛选股票...")
        
        thread = threading.Thread(target=self._screen_stocks_thread, args=(rule_text,))
        thread.daemon = True
        thread.start()
        
    def _screen_stocks_thread(self, rule_text):
        """在线程中执行股票筛选"""
        try:
            # 创建新的事件循环
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # 执行筛选
            stocks = loop.run_until_complete(
                self.analyzer.screen_stocks_async(
                    rule_text=rule_text,
                    limit=20,
                    progress_callback=self._update_progress
                )
            )
            
            loop.close()
            
            # 更新UI
            self.root.after(0, self._update_results, stocks)
            
        except Exception as e:
            self.root.after(0, self._show_error, f"筛选失败: {e}")
        finally:
            self.root.after(0, self._stop_progress)
            
    def _update_progress(self, message):
        """更新进度信息"""
        self.root.after(0, lambda: self.status_var.set(message))
        
    def _update_results(self, stocks):
        """更新结果显示"""
        # 清空现有结果
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        self.current_stocks = stocks
        
        if not stocks:
            self.status_var.set("未找到符合条件的股票")
            return
            
        # 添加股票数据
        for stock in stocks:
            market_cap_yi = stock.market_cap / 100000000  # 转换为亿元
            self.tree.insert('', tk.END, values=(
                stock.symbol,
                stock.name,
                f"¥{stock.current_price:.2f}",
                f"{stock.change_pct:+.2f}%",
                f"{market_cap_yi:.1f}",
                f"{stock.rsi:.1f}",
                stock.recommendation,
                stock.technical_score
            ))
            
        self.status_var.set(f"找到 {len(stocks)} 只符合条件的股票")
        
    def _show_error(self, error_msg):
        """显示错误信息"""
        messagebox.showerror("错误", error_msg)
        self.status_var.set("筛选失败")
        
    def _stop_progress(self):
        """停止进度条"""
        self.progress.stop()
        
    def on_stock_double_click(self, event):
        """双击股票进行详细分析"""
        selection = self.tree.selection()
        if not selection:
            return
            
        item = self.tree.item(selection[0])
        symbol = item['values'][0]
        name = item['values'][1]
        
        # 在新线程中执行分析
        self.status_var.set(f"正在分析 {symbol} {name}...")
        thread = threading.Thread(target=self._analyze_stock_thread, args=(symbol, name))
        thread.daemon = True
        thread.start()
        
    def _analyze_stock_thread(self, symbol, name):
        """在线程中执行个股分析"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            analysis = loop.run_until_complete(
                self.analyzer.analyze_stock_async(
                    symbol,
                    progress_callback=self._update_progress
                )
            )
            
            loop.close()
            
            if analysis:
                self.root.after(0, self._show_analysis_result, symbol, name, analysis)
            else:
                self.root.after(0, lambda: messagebox.showwarning("警告", f"无法获取 {symbol} 的分析数据"))
                
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("错误", f"分析失败: {e}"))
        finally:
            self.root.after(0, lambda: self.status_var.set("就绪"))
            
    def _show_analysis_result(self, symbol, name, analysis):
        """显示分析结果"""
        # 创建新窗口显示详细分析
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"{symbol} {name} - 详细分析")
        detail_window.geometry("600x500")
        
        # 创建滚动文本框
        text_frame = ttk.Frame(detail_window, padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD, width=70, height=30)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        # 格式化分析结果
        result_text = f"""股票代码: {analysis.symbol}
股票名称: {analysis.name}

=== 基本信息 ===
当前价格: ¥{analysis.current_price:.2f}
涨跌幅: {analysis.change_pct:+.2f}%
成交量: {analysis.volume:,}
市值: {analysis.market_cap/100000000:.1f}亿元
市盈率: {analysis.pe_ratio:.2f}
市净率: {analysis.pb_ratio:.2f}
换手率: {analysis.turnover_rate:.2f}%

=== 技术指标 ===
RSI: {analysis.rsi:.2f}
MA5: ¥{analysis.ma5:.2f}
MA20: ¥{analysis.ma20:.2f}
技术评分: {analysis.technical_score}/100

=== 投资建议 ===
{analysis.recommendation}

=== 技术分析说明 ===
"""
        
        # 添加技术分析说明
        if analysis.current_price > analysis.ma5 > analysis.ma20:
            result_text += "• 价格位于短期和长期均线之上，趋势向好\n"
        elif analysis.current_price > analysis.ma5:
            result_text += "• 价格位于短期均线之上，短期趋势良好\n"
        elif analysis.current_price < analysis.ma5 < analysis.ma20:
            result_text += "• 价格位于均线之下，趋势偏弱\n"
            
        if analysis.rsi > 70:
            result_text += "• RSI超过70，可能存在超买风险\n"
        elif analysis.rsi < 30:
            result_text += "• RSI低于30，可能存在超卖机会\n"
        else:
            result_text += "• RSI处于正常区间\n"
            
        if analysis.change_pct > 5:
            result_text += "• 今日涨幅较大，注意风险控制\n"
        elif analysis.change_pct < -5:
            result_text += "• 今日跌幅较大，可关注反弹机会\n"
            
        text_widget.insert(tk.END, result_text)
        text_widget.config(state=tk.DISABLED)
        
    def clear_results(self):
        """清空结果"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.current_stocks = []
        self.status_var.set("结果已清空")
        
    def export_data(self):
        """导出数据"""
        if not self.current_stocks:
            messagebox.showwarning("警告", "没有数据可导出")
            return
            
        try:
            from tkinter import filedialog
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV文件", "*.csv"), ("所有文件", "*.*")]
            )
            
            if filename:
                import csv
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(['代码', '名称', '价格', '涨跌幅', '市值(元)', 'RSI', '建议', '评分'])
                    
                    for stock in self.current_stocks:
                        writer.writerow([
                            stock.symbol,
                            stock.name,
                            stock.current_price,
                            stock.change_pct,
                            stock.market_cap,
                            stock.rsi,
                            stock.recommendation,
                            stock.technical_score
                        ])
                        
                messagebox.showinfo("成功", f"数据已导出到: {filename}")
                
        except Exception as e:
            messagebox.showerror("错误", f"导出失败: {e}")
            
    def show_cache_stats(self):
        """显示缓存统计"""
        try:
            stats = self.data_manager.get_cache_stats()
            
            stats_text = f"""缓存统计信息:

缓存项数量: {stats.get('cache_count', 0)}
股票数据数量: {stats.get('stock_data_count', 0)}
内存缓存数量: {stats.get('memory_cache_count', 0)}
数据库大小: {stats.get('db_size_mb', 0):.2f} MB
数据目录: {stats.get('data_dir', 'N/A')}"""
            
            messagebox.showinfo("缓存统计", stats_text)
            
        except Exception as e:
            messagebox.showerror("错误", f"获取缓存统计失败: {e}")
            
    def run_tests(self):
        """运行功能测试"""
        self.status_var.set("正在运行功能测试...")
        thread = threading.Thread(target=self._run_tests_thread)
        thread.daemon = True
        thread.start()
        
    def _run_tests_thread(self):
        """在线程中运行测试"""
        try:
            # 导入测试模块
            import subprocess
            result = subprocess.run(
                [sys.executable, "test_android_app.py"],
                capture_output=True,
                text=True,
                cwd=os.path.dirname(os.path.abspath(__file__))
            )
            
            self.root.after(0, self._show_test_results, result.stdout, result.stderr)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("错误", f"测试运行失败: {e}"))
        finally:
            self.root.after(0, lambda: self.status_var.set("就绪"))
            
    def _show_test_results(self, stdout, stderr):
        """显示测试结果"""
        # 创建新窗口显示测试结果
        test_window = tk.Toplevel(self.root)
        test_window.title("功能测试结果")
        test_window.geometry("800x600")
        
        # 创建滚动文本框
        text_frame = ttk.Frame(test_window, padding="10")
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True)
        
        # 显示测试结果
        if stdout:
            text_widget.insert(tk.END, "=== 测试输出 ===\n")
            text_widget.insert(tk.END, stdout)
            
        if stderr:
            text_widget.insert(tk.END, "\n=== 错误输出 ===\n")
            text_widget.insert(tk.END, stderr)
            
        text_widget.config(state=tk.DISABLED)
        
    def run(self):
        """运行应用"""
        self.root.mainloop()

def main():
    """主函数"""
    print("启动Windows测试版股票分析应用...")
    
    try:
        app = WindowsStockTestApp()
        app.run()
    except Exception as e:
        print(f"应用启动失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()