#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android UI组件库
为股票分析应用提供移动端优化的UI组件
"""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.card import Card
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.slider import Slider
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.metrics import dp
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.event import EventDispatcher
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton, MDFlatButton
from kivymd.uix.textfield import MDTextField
from kivymd.uix.selectioncontrol import MDSwitch
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.dialog import MDDialog
from kivymd.uix.list import OneLineListItem, TwoLineListItem, ThreeLineListItem
from kivymd.uix.chip import MDChip
from kivymd.uix.snackbar import Snackbar
from kivymd.theming import ThemableBehavior
from typing import Dict, List, Optional, Callable, Any
import threading
from datetime import datetime

class StockCard(MDCard):
    """股票卡片组件"""
    
    def __init__(self, stock_data: Dict, on_click: Optional[Callable] = None, **kwargs):
        super().__init__(**kwargs)
        self.stock_data = stock_data
        self.on_click_callback = on_click
        
        # 设置卡片样式
        self.elevation = 2
        self.radius = [10]
        self.size_hint_y = None
        self.height = dp(120)
        self.padding = dp(16)
        self.spacing = dp(8)
        self.orientation = 'vertical'
        
        # 创建内容
        self._create_content()
        
        # 绑定点击事件
        self.bind(on_release=self._on_card_click)
    
    def _create_content(self):
        """创建卡片内容"""
        # 主要信息行
        main_layout = BoxLayout(orientation='horizontal', size_hint_y=0.4)
        
        # 股票名称和代码
        name_layout = BoxLayout(orientation='vertical', size_hint_x=0.6)
        
        name_label = MDLabel(
            text=self.stock_data.get('name', '未知股票'),
            theme_text_color='Primary',
            font_style='Subtitle1',
            size_hint_y=0.6
        )
        
        code_label = MDLabel(
            text=self.stock_data.get('symbol', '000000'),
            theme_text_color='Secondary',
            font_style='Caption',
            size_hint_y=0.4
        )
        
        name_layout.add_widget(name_label)
        name_layout.add_widget(code_label)
        
        # 价格信息
        price_layout = BoxLayout(orientation='vertical', size_hint_x=0.4)
        
        current_price = self.stock_data.get('current_price', 0)
        change_pct = self.stock_data.get('change_pct', 0)
        
        price_label = MDLabel(
            text=f"¥{current_price:.2f}",
            theme_text_color='Primary',
            font_style='Subtitle1',
            halign='right',
            size_hint_y=0.6
        )
        
        # 涨跌幅颜色
        change_color = 'Custom'
        if change_pct > 0:
            change_text_color = [1, 0.2, 0.2, 1]  # 红色
            change_text = f"+{change_pct:.2f}%"
        elif change_pct < 0:
            change_text_color = [0.2, 0.8, 0.2, 1]  # 绿色
            change_text = f"{change_pct:.2f}%"
        else:
            change_text_color = [0.5, 0.5, 0.5, 1]  # 灰色
            change_text = "0.00%"
        
        change_label = MDLabel(
            text=change_text,
            theme_text_color=change_color,
            text_color=change_text_color,
            font_style='Caption',
            halign='right',
            size_hint_y=0.4
        )
        
        price_layout.add_widget(price_label)
        price_layout.add_widget(change_label)
        
        main_layout.add_widget(name_layout)
        main_layout.add_widget(price_layout)
        
        # 技术指标行
        indicators_layout = BoxLayout(orientation='horizontal', size_hint_y=0.3, spacing=dp(8))
        
        # RSI指标
        rsi = self.stock_data.get('rsi', 50)
        rsi_chip = MDChip(
            text=f"RSI: {rsi:.1f}",
            size_hint_x=None,
            width=dp(80),
            height=dp(24)
        )
        
        # 技术评分
        score = self.stock_data.get('technical_score', 50)
        score_chip = MDChip(
            text=f"评分: {score}",
            size_hint_x=None,
            width=dp(80),
            height=dp(24)
        )
        
        # 投资建议
        recommendation = self.stock_data.get('recommendation', '观望')
        rec_chip = MDChip(
            text=recommendation,
            size_hint_x=None,
            width=dp(80),
            height=dp(24)
        )
        
        indicators_layout.add_widget(rsi_chip)
        indicators_layout.add_widget(score_chip)
        indicators_layout.add_widget(rec_chip)
        
        # 市值和成交量行
        stats_layout = BoxLayout(orientation='horizontal', size_hint_y=0.3)
        
        market_cap = self.stock_data.get('market_cap', 0)
        volume = self.stock_data.get('volume', 0)
        
        market_cap_text = self._format_large_number(market_cap, '元')
        volume_text = self._format_large_number(volume, '股')
        
        stats_label = MDLabel(
            text=f"市值: {market_cap_text} | 成交量: {volume_text}",
            theme_text_color='Secondary',
            font_style='Caption'
        )
        
        stats_layout.add_widget(stats_label)
        
        # 添加所有布局到卡片
        self.add_widget(main_layout)
        self.add_widget(indicators_layout)
        self.add_widget(stats_layout)
    
    def _format_large_number(self, number: float, unit: str) -> str:
        """格式化大数字"""
        if number >= 100000000:  # 亿
            return f"{number/100000000:.1f}亿{unit}"
        elif number >= 10000:  # 万
            return f"{number/10000:.1f}万{unit}"
        else:
            return f"{number:.0f}{unit}"
    
    def _on_card_click(self, instance):
        """卡片点击事件"""
        if self.on_click_callback:
            self.on_click_callback(self.stock_data)

class LoadingDialog(MDDialog):
    """加载对话框"""
    
    def __init__(self, title: str = "加载中", text: str = "请稍候...", **kwargs):
        self.progress_bar = MDProgressBar()
        
        content_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(16),
            size_hint_y=None,
            height=dp(100)
        )
        
        text_label = MDLabel(
            text=text,
            theme_text_color='Secondary',
            halign='center'
        )
        
        content_layout.add_widget(text_label)
        content_layout.add_widget(self.progress_bar)
        
        super().__init__(
            title=title,
            type="custom",
            content_cls=content_layout,
            auto_dismiss=False,
            **kwargs
        )
        
        self.current_text = text
    
    def update_text(self, text: str):
        """更新加载文本"""
        self.current_text = text
        if hasattr(self, 'content_cls') and self.content_cls:
            for child in self.content_cls.children:
                if isinstance(child, MDLabel):
                    child.text = text
                    break
    
    def set_progress(self, value: float):
        """设置进度值 (0-100)"""
        self.progress_bar.value = value

class StockChart(BoxLayout):
    """股票图表组件"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.data = []
        self.chart_type = 'line'  # line, candle
        
        # 创建图表区域
        self._create_chart_area()
    
    def _create_chart_area(self):
        """创建图表区域"""
        # 图表标题
        self.title_label = MDLabel(
            text="股价走势图",
            theme_text_color='Primary',
            font_style='H6',
            size_hint_y=None,
            height=dp(40),
            halign='center'
        )
        
        # 图表画布
        self.chart_canvas = BoxLayout(
            size_hint_y=0.8
        )
        
        # 控制按钮
        controls_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(40),
            spacing=dp(8)
        )
        
        line_btn = MDFlatButton(
            text="折线图",
            on_release=lambda x: self.set_chart_type('line')
        )
        
        candle_btn = MDFlatButton(
            text="K线图",
            on_release=lambda x: self.set_chart_type('candle')
        )
        
        controls_layout.add_widget(line_btn)
        controls_layout.add_widget(candle_btn)
        
        self.add_widget(self.title_label)
        self.add_widget(self.chart_canvas)
        self.add_widget(controls_layout)
    
    def set_data(self, data: List[Dict], title: str = "股价走势图"):
        """设置图表数据"""
        self.data = data
        self.title_label.text = title
        self._draw_chart()
    
    def set_chart_type(self, chart_type: str):
        """设置图表类型"""
        self.chart_type = chart_type
        self._draw_chart()
    
    def _draw_chart(self):
        """绘制图表"""
        if not self.data:
            return
        
        # 清空画布
        self.chart_canvas.clear_widgets()
        
        # 创建简单的文本图表（实际项目中可以使用matplotlib或其他图表库）
        chart_text = self._generate_text_chart()
        
        chart_label = MDLabel(
            text=chart_text,
            theme_text_color='Primary',
            font_style='Body2',
            halign='center',
            valign='middle'
        )
        
        self.chart_canvas.add_widget(chart_label)
    
    def _generate_text_chart(self) -> str:
        """生成文本图表"""
        if not self.data:
            return "暂无数据"
        
        try:
            # 获取最近几天的数据
            recent_data = self.data[-10:] if len(self.data) > 10 else self.data
            
            chart_lines = []
            chart_lines.append(f"📈 {self.chart_type.upper()}图表 (最近{len(recent_data)}天)")
            chart_lines.append("" + "="*40)
            
            for i, item in enumerate(recent_data):
                date = item.get('date', '').split('-')[-1]  # 只显示日期
                close = item.get('close', 0)
                change = item.get('pctChg', 0)
                
                # 简单的趋势指示
                if change > 0:
                    trend = "📈"
                elif change < 0:
                    trend = "📉"
                else:
                    trend = "➡️"
                
                line = f"{date}日: ¥{close:.2f} {trend} {change:+.2f}%"
                chart_lines.append(line)
            
            return "\n".join(chart_lines)
            
        except Exception as e:
            return f"图表生成失败: {str(e)}"

class SearchBar(BoxLayout):
    """搜索栏组件"""
    
    def __init__(self, on_search: Optional[Callable] = None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'horizontal'
        self.size_hint_y = None
        self.height = dp(56)
        self.spacing = dp(8)
        self.padding = dp(8)
        
        self.on_search_callback = on_search
        
        # 搜索输入框
        self.search_input = MDTextField(
            hint_text="输入选股规则，如：股价大于10元且RSI小于70",
            size_hint_x=0.8,
            multiline=False
        )
        
        # 搜索按钮
        self.search_button = MDIconButton(
            icon="magnify",
            size_hint_x=0.2,
            on_release=self._on_search_click
        )
        
        self.add_widget(self.search_input)
        self.add_widget(self.search_button)
        
        # 绑定回车键
        self.search_input.bind(on_text_validate=self._on_search_click)
    
    def _on_search_click(self, instance):
        """搜索按钮点击事件"""
        if self.on_search_callback:
            search_text = self.search_input.text.strip()
            if search_text:
                self.on_search_callback(search_text)
    
    def get_search_text(self) -> str:
        """获取搜索文本"""
        return self.search_input.text.strip()
    
    def clear_search(self):
        """清空搜索"""
        self.search_input.text = ""

class FilterPanel(BoxLayout):
    """筛选面板组件"""
    
    def __init__(self, on_filter_change: Optional[Callable] = None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(200)
        self.padding = dp(16)
        self.spacing = dp(8)
        
        self.on_filter_change_callback = on_filter_change
        self.filters = {}
        
        self._create_filters()
    
    def _create_filters(self):
        """创建筛选控件"""
        # 标题
        title_label = MDLabel(
            text="筛选条件",
            theme_text_color='Primary',
            font_style='Subtitle1',
            size_hint_y=None,
            height=dp(30)
        )
        
        # 价格范围
        price_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
        price_label = MDLabel(text="价格范围:", size_hint_x=0.3)
        
        self.min_price_input = MDTextField(
            hint_text="最低价",
            size_hint_x=0.3,
            input_filter='float'
        )
        
        self.max_price_input = MDTextField(
            hint_text="最高价",
            size_hint_x=0.3,
            input_filter='float'
        )
        
        price_layout.add_widget(price_label)
        price_layout.add_widget(self.min_price_input)
        price_layout.add_widget(self.max_price_input)
        
        # 涨跌幅范围
        change_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40))
        change_label = MDLabel(text="涨跌幅(%):", size_hint_x=0.3)
        
        self.min_change_input = MDTextField(
            hint_text="最小涨跌幅",
            size_hint_x=0.3,
            input_filter='float'
        )
        
        self.max_change_input = MDTextField(
            hint_text="最大涨跌幅",
            size_hint_x=0.3,
            input_filter='float'
        )
        
        change_layout.add_widget(change_label)
        change_layout.add_widget(self.min_change_input)
        change_layout.add_widget(self.max_change_input)
        
        # 按钮
        button_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(40), spacing=dp(8))
        
        apply_button = MDRaisedButton(
            text="应用筛选",
            size_hint_x=0.5,
            on_release=self._apply_filters
        )
        
        reset_button = MDFlatButton(
            text="重置",
            size_hint_x=0.5,
            on_release=self._reset_filters
        )
        
        button_layout.add_widget(apply_button)
        button_layout.add_widget(reset_button)
        
        # 添加所有组件
        self.add_widget(title_label)
        self.add_widget(price_layout)
        self.add_widget(change_layout)
        self.add_widget(button_layout)
    
    def _apply_filters(self, instance):
        """应用筛选"""
        try:
            filters = {}
            
            # 价格筛选
            if self.min_price_input.text:
                filters['min_price'] = float(self.min_price_input.text)
            if self.max_price_input.text:
                filters['max_price'] = float(self.max_price_input.text)
            
            # 涨跌幅筛选
            if self.min_change_input.text:
                filters['min_change'] = float(self.min_change_input.text)
            if self.max_change_input.text:
                filters['max_change'] = float(self.max_change_input.text)
            
            self.filters = filters
            
            if self.on_filter_change_callback:
                self.on_filter_change_callback(filters)
                
        except ValueError:
            Snackbar(text="请输入有效的数字").open()
    
    def _reset_filters(self, instance):
        """重置筛选"""
        self.min_price_input.text = ""
        self.max_price_input.text = ""
        self.min_change_input.text = ""
        self.max_change_input.text = ""
        self.filters = {}
        
        if self.on_filter_change_callback:
            self.on_filter_change_callback({})
    
    def get_filters(self) -> Dict:
        """获取当前筛选条件"""
        return self.filters.copy()

class StockListView(ScrollView):
    """股票列表视图"""
    
    def __init__(self, on_stock_click: Optional[Callable] = None, **kwargs):
        super().__init__(**kwargs)
        self.on_stock_click_callback = on_stock_click
        
        # 创建列表容器
        self.list_layout = BoxLayout(
            orientation='vertical',
            spacing=dp(8),
            padding=dp(8),
            size_hint_y=None
        )
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        
        self.add_widget(self.list_layout)
        
        # 空状态提示
        self.empty_label = MDLabel(
            text="暂无数据\n请使用搜索功能查找股票",
            theme_text_color='Secondary',
            halign='center',
            valign='middle'
        )
    
    def set_stocks(self, stocks: List[Dict]):
        """设置股票列表"""
        # 清空现有内容
        self.list_layout.clear_widgets()
        
        if not stocks:
            self.list_layout.add_widget(self.empty_label)
            return
        
        # 添加股票卡片
        for stock in stocks:
            card = StockCard(
                stock_data=stock,
                on_click=self.on_stock_click_callback
            )
            self.list_layout.add_widget(card)
    
    def add_stock(self, stock: Dict):
        """添加单个股票"""
        # 如果是空状态，先移除空状态提示
        if self.empty_label in self.list_layout.children:
            self.list_layout.remove_widget(self.empty_label)
        
        card = StockCard(
            stock_data=stock,
            on_click=self.on_stock_click_callback
        )
        self.list_layout.add_widget(card)
    
    def clear_stocks(self):
        """清空股票列表"""
        self.list_layout.clear_widgets()
        self.list_layout.add_widget(self.empty_label)
    
    def get_stock_count(self) -> int:
        """获取股票数量"""
        count = len(self.list_layout.children)
        if self.empty_label in self.list_layout.children:
            count -= 1
        return count

class AnalysisResultDialog(MDDialog):
    """分析结果对话框"""
    
    def __init__(self, stock_data: Dict, analysis_result: Dict, **kwargs):
        self.stock_data = stock_data
        self.analysis_result = analysis_result
        
        # 创建内容布局
        content_layout = self._create_content()
        
        super().__init__(
            title=f"{stock_data.get('name', '未知股票')} 分析报告",
            type="custom",
            content_cls=content_layout,
            buttons=[
                MDFlatButton(
                    text="关闭",
                    on_release=lambda x: self.dismiss()
                )
            ],
            **kwargs
        )
    
    def _create_content(self) -> BoxLayout:
        """创建对话框内容"""
        content = BoxLayout(
            orientation='vertical',
            spacing=dp(16),
            size_hint_y=None,
            height=dp(400)
        )
        
        # 基本信息
        info_text = f"""📊 基本信息
股票代码: {self.stock_data.get('symbol', 'N/A')}
当前价格: ¥{self.analysis_result.get('current_price', 0):.2f}
今日涨跌: {self.analysis_result.get('change_pct', 0):+.2f}%
成交量: {self._format_volume(self.analysis_result.get('volume', 0))}
"""
        
        info_label = MDLabel(
            text=info_text,
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(120)
        )
        
        # 技术指标
        indicators_text = f"""📈 技术指标
5日均线: ¥{self.analysis_result.get('ma5', 0):.2f}
20日均线: ¥{self.analysis_result.get('ma20', 0):.2f}
RSI: {self.analysis_result.get('rsi', 50):.2f}
MACD: {self.analysis_result.get('macd', 0):.4f}
"""
        
        indicators_label = MDLabel(
            text=indicators_text,
            theme_text_color='Primary',
            size_hint_y=None,
            height=dp(120)
        )
        
        # 分析报告
        report_text = self.analysis_result.get('analysis_report', '暂无分析报告')
        
        report_scroll = ScrollView(size_hint_y=0.4)
        report_label = MDLabel(
            text=report_text,
            theme_text_color='Primary',
            text_size=(None, None),
            valign='top'
        )
        report_scroll.add_widget(report_label)
        
        content.add_widget(info_label)
        content.add_widget(indicators_label)
        content.add_widget(report_scroll)
        
        return content
    
    def _format_volume(self, volume: int) -> str:
        """格式化成交量"""
        if volume >= 100000000:  # 亿
            return f"{volume/100000000:.1f}亿股"
        elif volume >= 10000:  # 万
            return f"{volume/10000:.1f}万股"
        else:
            return f"{volume}股"

class SettingsPanel(BoxLayout):
    """设置面板"""
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = dp(16)
        self.spacing = dp(16)
        
        self._create_settings()
    
    def _create_settings(self):
        """创建设置选项"""
        # 标题
        title_label = MDLabel(
            text="应用设置",
            theme_text_color='Primary',
            font_style='H6',
            size_hint_y=None,
            height=dp(40)
        )
        
        # 主题设置
        theme_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48)
        )
        
        theme_label = MDLabel(
            text="深色主题",
            size_hint_x=0.7
        )
        
        self.theme_switch = MDSwitch(
            size_hint_x=0.3
        )
        
        theme_layout.add_widget(theme_label)
        theme_layout.add_widget(self.theme_switch)
        
        # 缓存设置
        cache_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48)
        )
        
        cache_label = MDLabel(
            text="启用数据缓存",
            size_hint_x=0.7
        )
        
        self.cache_switch = MDSwitch(
            active=True,
            size_hint_x=0.3
        )
        
        cache_layout.add_widget(cache_label)
        cache_layout.add_widget(self.cache_switch)
        
        # 清除缓存按钮
        clear_cache_button = MDRaisedButton(
            text="清除缓存",
            size_hint_y=None,
            height=dp(40),
            on_release=self._clear_cache
        )
        
        # 关于信息
        about_text = """📱 智能股票分析 Android版
版本: 1.0.0

🔍 功能特性:
• 智能选股规则解析
• 实时股票数据获取
• 技术指标分析
• 移动端优化界面

💡 使用提示:
在搜索框中输入自然语言选股规则，
如"股价大于10元且RSI小于70"。
"""
        
        about_label = MDLabel(
            text=about_text,
            theme_text_color='Secondary',
            size_hint_y=None,
            height=dp(200)
        )
        
        # 添加所有组件
        self.add_widget(title_label)
        self.add_widget(theme_layout)
        self.add_widget(cache_layout)
        self.add_widget(clear_cache_button)
        self.add_widget(about_label)
    
    def _clear_cache(self, instance):
        """清除缓存"""
        try:
            from android_data_manager import get_data_manager
            data_manager = get_data_manager()
            if data_manager.clear_all_cache():
                Snackbar(text="缓存已清除").open()
            else:
                Snackbar(text="清除缓存失败").open()
        except Exception as e:
            Snackbar(text=f"清除缓存失败: {str(e)}").open()
    
    def get_settings(self) -> Dict:
        """获取设置"""
        return {
            'dark_theme': self.theme_switch.active,
            'enable_cache': self.cache_switch.active
        }
    
    def set_settings(self, settings: Dict):
        """设置配置"""
        self.theme_switch.active = settings.get('dark_theme', False)
        self.cache_switch.active = settings.get('enable_cache', True)

def show_snackbar(text: str, duration: float = 3.0):
    """显示提示消息"""
    Snackbar(text=text, duration=duration).open()

def show_error_dialog(title: str, message: str):
    """显示错误对话框"""
    dialog = MDDialog(
        title=title,
        text=message,
        buttons=[
            MDFlatButton(
                text="确定",
                on_release=lambda x: dialog.dismiss()
            )
        ]
    )
    dialog.open()

def show_confirm_dialog(title: str, message: str, on_confirm: Callable, on_cancel: Optional[Callable] = None):
    """显示确认对话框"""
    def confirm_action(instance):
        dialog.dismiss()
        if on_confirm:
            on_confirm()
    
    def cancel_action(instance):
        dialog.dismiss()
        if on_cancel:
            on_cancel()
    
    dialog = MDDialog(
        title=title,
        text=message,
        buttons=[
            MDFlatButton(
                text="取消",
                on_release=cancel_action
            ),
            MDRaisedButton(
                text="确定",
                on_release=confirm_action
            )
        ]
    )
    dialog.open()