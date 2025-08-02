#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能股票分析系统 - Android版本
使用Kivy框架构建的移动端应用
"""

import os
import sys
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.clock import Clock
from kivy.logger import Logger
from kivy.utils import platform
from kivy.metrics import dp
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.label import MDLabel
from kivymd.uix.card import MDCard
from kivymd.uix.list import MDList, OneLineListItem, TwoLineListItem
from kivymd.uix.toolbar import MDToolbar
from kivymd.uix.navigationdrawer import MDNavigationDrawer
from kivymd.uix.screen import MDScreen
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.dialog import MDDialog
from kivymd.uix.snackbar import Snackbar

import threading
import asyncio
from datetime import datetime
import json

# 导入核心分析模块
try:
    from stock_analyzer import StockAnalyzer
    from enhanced_nlp_parser import EnhancedNLPParser
except ImportError as e:
    Logger.error(f"StockApp: 导入分析模块失败: {e}")
    StockAnalyzer = None
    EnhancedNLPParser = None

class LoadingPopup(Popup):
    """加载提示弹窗"""
    def __init__(self, message="加载中...", **kwargs):
        super().__init__(**kwargs)
        self.title = "请稍候"
        self.size_hint = (0.8, 0.3)
        self.auto_dismiss = False
        
        layout = BoxLayout(orientation='vertical', padding=dp(20), spacing=dp(10))
        layout.add_widget(Label(text=message, size_hint_y=0.7))
        
        progress = ProgressBar()
        progress.pulse = True
        layout.add_widget(progress)
        
        self.content = layout

class StockListScreen(MDScreen):
    """股票列表界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'stock_list'
        self.build_ui()
        
    def build_ui(self):
        """构建界面"""
        layout = MDBoxLayout(orientation='vertical')
        
        # 工具栏
        toolbar = MDToolbar(
            title="智能选股",
            elevation=10,
            size_hint_y=None,
            height=dp(56)
        )
        layout.add_widget(toolbar)
        
        # 搜索输入框
        search_layout = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(80),
            padding=dp(16),
            spacing=dp(10)
        )
        
        self.rule_input = MDTextField(
            hint_text="输入选股规则（如：股价大于10元且涨幅大于3%）",
            multiline=True,
            size_hint_x=0.7
        )
        search_layout.add_widget(self.rule_input)
        
        search_btn = MDRaisedButton(
            text="筛选",
            size_hint_x=0.3,
            on_release=self.start_screening
        )
        search_layout.add_widget(search_btn)
        
        layout.add_widget(search_layout)
        
        # 预设规则按钮
        preset_layout = MDBoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(50),
            padding=dp(16),
            spacing=dp(5)
        )
        
        preset_rules = [
            "股价>10元",
            "涨幅>5%",
            "市值>50亿",
            "PE<30"
        ]
        
        for rule in preset_rules:
            btn = MDFlatButton(
                text=rule,
                size_hint_x=0.25,
                on_release=lambda x, r=rule: self.set_preset_rule(r)
            )
            preset_layout.add_widget(btn)
        
        layout.add_widget(preset_layout)
        
        # 结果列表
        self.result_list = MDList()
        scroll = ScrollView()
        scroll.add_widget(self.result_list)
        layout.add_widget(scroll)
        
        self.add_widget(layout)
    
    def set_preset_rule(self, rule):
        """设置预设规则"""
        self.rule_input.text = rule
    
    def start_screening(self, instance):
        """开始筛选股票"""
        rule_text = self.rule_input.text.strip()
        if not rule_text:
            Snackbar(text="请输入选股规则").open()
            return
        
        # 显示加载提示
        self.loading_popup = LoadingPopup("正在筛选股票...")
        self.loading_popup.open()
        
        # 在后台线程中执行筛选
        threading.Thread(target=self.perform_screening, args=(rule_text,)).start()
    
    def perform_screening(self, rule_text):
        """执行股票筛选"""
        try:
            # 这里调用股票分析器
            if StockAnalyzer:
                analyzer = StockAnalyzer()
                stocks = analyzer.screen_stocks_by_rule(rule_text, limit=50)
                
                # 在主线程中更新UI
                Clock.schedule_once(lambda dt: self.update_results(stocks), 0)
            else:
                # 模拟数据
                mock_stocks = self.generate_mock_data()
                Clock.schedule_once(lambda dt: self.update_results(mock_stocks), 2)
                
        except Exception as e:
            Logger.error(f"StockApp: 筛选失败: {e}")
            Clock.schedule_once(lambda dt: self.show_error(str(e)), 0)
    
    def generate_mock_data(self):
        """生成模拟数据"""
        import random
        stocks = []
        for i in range(20):
            stock = {
                'code': f'{600000 + i:06d}',
                'name': f'测试股票{i+1}',
                'price': round(random.uniform(10, 50), 2),
                'change_pct': round(random.uniform(-5, 8), 2),
                'volume': random.randint(1000000, 50000000),
                'market_cap': round(random.uniform(10, 500), 2)
            }
            stocks.append(stock)
        return stocks
    
    def update_results(self, stocks):
        """更新结果列表"""
        self.loading_popup.dismiss()
        self.result_list.clear_widgets()
        
        if not stocks:
            self.result_list.add_widget(
                OneLineListItem(text="未找到符合条件的股票")
            )
            return
        
        for stock in stocks:
            if isinstance(stock, dict):
                # 模拟数据格式
                text = f"{stock['code']} {stock['name']}"
                secondary_text = f"价格: {stock['price']}元 涨幅: {stock['change_pct']}%"
            else:
                # 实际数据格式
                text = f"{stock.symbol} {stock.name}"
                secondary_text = f"价格: {stock.current_price}元 涨幅: {stock.change_pct}%"
            
            item = TwoLineListItem(
                text=text,
                secondary_text=secondary_text,
                on_release=lambda x, s=stock: self.show_stock_detail(s)
            )
            self.result_list.add_widget(item)
    
    def show_stock_detail(self, stock):
        """显示股票详情"""
        # 切换到股票详情界面
        app = App.get_running_app()
        app.root.current = 'stock_detail'
        app.root.get_screen('stock_detail').load_stock(stock)
    
    def show_error(self, error_msg):
        """显示错误信息"""
        self.loading_popup.dismiss()
        Snackbar(text=f"筛选失败: {error_msg}").open()

class StockDetailScreen(MDScreen):
    """股票详情界面"""
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'stock_detail'
        self.build_ui()
        
    def build_ui(self):
        """构建界面"""
        layout = MDBoxLayout(orientation='vertical')
        
        # 工具栏
        toolbar = MDToolbar(
            title="股票详情",
            elevation=10,
            size_hint_y=None,
            height=dp(56),
            left_action_items=[["arrow-left", lambda x: self.go_back()]]
        )
        layout.add_widget(toolbar)
        
        # 股票信息卡片
        self.info_card = MDCard(
            size_hint_y=None,
            height=dp(200),
            padding=dp(16),
            margin=dp(16),
            elevation=5
        )
        
        info_layout = MDBoxLayout(orientation='vertical')
        self.stock_name_label = MDLabel(
            text="股票名称",
            theme_text_color="Primary",
            font_style="H5"
        )
        self.stock_price_label = MDLabel(
            text="价格信息",
            theme_text_color="Secondary"
        )
        self.stock_info_label = MDLabel(
            text="详细信息",
            theme_text_color="Secondary"
        )
        
        info_layout.add_widget(self.stock_name_label)
        info_layout.add_widget(self.stock_price_label)
        info_layout.add_widget(self.stock_info_label)
        
        self.info_card.add_widget(info_layout)
        layout.add_widget(self.info_card)
        
        # 分析按钮
        analyze_btn = MDRaisedButton(
            text="技术分析",
            size_hint_y=None,
            height=dp(50),
            pos_hint={'center_x': 0.5},
            on_release=self.start_analysis
        )
        layout.add_widget(analyze_btn)
        
        # 分析结果区域
        self.analysis_result = MDLabel(
            text="点击'技术分析'查看详细分析结果",
            theme_text_color="Secondary",
            halign="center"
        )
        layout.add_widget(self.analysis_result)
        
        self.add_widget(layout)
        self.current_stock = None
    
    def load_stock(self, stock):
        """加载股票信息"""
        self.current_stock = stock
        
        if isinstance(stock, dict):
            # 模拟数据格式
            self.stock_name_label.text = f"{stock['code']} {stock['name']}"
            self.stock_price_label.text = f"当前价格: {stock['price']}元"
            self.stock_info_label.text = f"涨跌幅: {stock['change_pct']}% | 市值: {stock['market_cap']}亿"
        else:
            # 实际数据格式
            self.stock_name_label.text = f"{stock.symbol} {stock.name}"
            self.stock_price_label.text = f"当前价格: {stock.current_price}元"
            self.stock_info_label.text = f"涨跌幅: {stock.change_pct}% | 市值: {stock.market_cap/100000000:.2f}亿"
    
    def start_analysis(self, instance):
        """开始技术分析"""
        if not self.current_stock:
            Snackbar(text="请先选择股票").open()
            return
        
        # 显示加载提示
        self.loading_popup = LoadingPopup("正在分析...")
        self.loading_popup.open()
        
        # 在后台线程中执行分析
        threading.Thread(target=self.perform_analysis).start()
    
    def perform_analysis(self):
        """执行技术分析"""
        try:
            # 模拟分析过程
            import time
            time.sleep(2)
            
            # 生成模拟分析结果
            analysis_text = self.generate_mock_analysis()
            
            # 在主线程中更新UI
            Clock.schedule_once(lambda dt: self.update_analysis_result(analysis_text), 0)
            
        except Exception as e:
            Logger.error(f"StockApp: 分析失败: {e}")
            Clock.schedule_once(lambda dt: self.show_analysis_error(str(e)), 0)
    
    def generate_mock_analysis(self):
        """生成模拟分析结果"""
        import random
        
        rsi = round(random.uniform(30, 70), 2)
        ma5 = round(random.uniform(15, 25), 2)
        ma20 = round(random.uniform(18, 22), 2)
        
        analysis = f"""技术分析结果：
        
📊 技术指标：
• RSI: {rsi} {'(超买)' if rsi > 70 else '(超卖)' if rsi < 30 else '(正常)'}
• 5日均线: {ma5}元
• 20日均线: {ma20}元

📈 趋势分析：
• 短期趋势: {'上涨' if ma5 > ma20 else '下跌'}
• 支撑位: {ma20 * 0.95:.2f}元
• 阻力位: {ma20 * 1.05:.2f}元

💡 投资建议：
{'建议关注，等待回调买入机会' if rsi < 50 else '谨慎操作，注意风险控制'}
        """
        
        return analysis
    
    def update_analysis_result(self, analysis_text):
        """更新分析结果"""
        self.loading_popup.dismiss()
        self.analysis_result.text = analysis_text
    
    def show_analysis_error(self, error_msg):
        """显示分析错误"""
        self.loading_popup.dismiss()
        Snackbar(text=f"分析失败: {error_msg}").open()
    
    def go_back(self):
        """返回上一页"""
        app = App.get_running_app()
        app.root.current = 'stock_list'

class StockAnalysisApp(MDApp):
    """主应用类"""
    
    def build(self):
        """构建应用"""
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        
        # 创建屏幕管理器
        sm = MDScreenManager()
        
        # 添加屏幕
        sm.add_widget(StockListScreen())
        sm.add_widget(StockDetailScreen())
        
        return sm
    
    def on_start(self):
        """应用启动时调用"""
        Logger.info("StockApp: 应用启动")
        
        # 检查网络连接
        self.check_network_connection()
    
    def check_network_connection(self):
        """检查网络连接"""
        try:
            import urllib.request
            urllib.request.urlopen('http://www.baidu.com', timeout=5)
            Logger.info("StockApp: 网络连接正常")
        except:
            Logger.warning("StockApp: 网络连接异常")
            Snackbar(text="网络连接异常，部分功能可能受限").open()
    
    def on_pause(self):
        """应用暂停时调用"""
        Logger.info("StockApp: 应用暂停")
        return True
    
    def on_resume(self):
        """应用恢复时调用"""
        Logger.info("StockApp: 应用恢复")

if __name__ == '__main__':
    StockAnalysisApp().run()