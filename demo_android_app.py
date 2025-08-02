#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
股票分析Android应用演示
这是一个简化的演示版本，展示核心功能
"""

import os
import sys
import asyncio
from typing import List, Optional

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from kivy.app import App
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.label import Label
    from kivy.uix.button import Button
    from kivy.uix.textinput import TextInput
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.gridlayout import GridLayout
    from kivy.clock import Clock
    from kivy.uix.popup import Popup
    
    from kivymd.app import MDApp
    from kivymd.uix.card import MDCard
    from kivymd.uix.label import MDLabel
    from kivymd.uix.button import MDRaisedButton
    from kivymd.uix.textfield import MDTextField
    from kivymd.uix.boxlayout import MDBoxLayout
    from kivymd.uix.scrollview import MDScrollView
    from kivymd.uix.gridlayout import MDGridLayout
    from kivymd.uix.dialog import MDDialog
    from kivymd.uix.progressbar import MDProgressBar
    
    KIVY_AVAILABLE = True
except ImportError:
    KIVY_AVAILABLE = False
    print("Kivy/KivyMD未安装，将使用控制台模式演示")

# 导入我们的模块
try:
    from android_stock_analyzer import AndroidStockAnalyzer, AndroidStockData
    from android_data_manager import AndroidDataManager
except ImportError as e:
    print(f"导入Android模块失败: {e}")
    sys.exit(1)

class StockAnalysisDemo:
    """股票分析演示类"""
    
    def __init__(self):
        self.analyzer = AndroidStockAnalyzer()
        self.data_manager = AndroidDataManager()
        
    async def demo_stock_screening(self):
        """演示股票筛选功能"""
        print("\n=== 股票筛选演示 ===")
        
        # 测试不同的筛选规则
        rules = [
            "市值大于100亿",
            "涨幅大于5%",
            "RSI小于30",
            "价格在10到50之间"
        ]
        
        for rule in rules:
            print(f"\n筛选规则: {rule}")
            try:
                stocks = await self.analyzer.screen_stocks_async(
                    rule_text=rule,
                    limit=5,
                    progress_callback=lambda msg: print(f"  进度: {msg}")
                )
                
                if stocks:
                    print(f"找到 {len(stocks)} 只股票:")
                    for stock in stocks[:3]:  # 只显示前3只
                        print(f"  {stock.symbol} {stock.name}: "
                              f"¥{stock.current_price} ({stock.change_pct:+.2f}%) "
                              f"- {stock.recommendation}")
                else:
                    print("  未找到符合条件的股票")
                    
            except Exception as e:
                print(f"  筛选失败: {e}")
    
    async def demo_stock_analysis(self):
        """演示个股分析功能"""
        print("\n=== 个股分析演示 ===")
        
        # 获取一些股票进行分析
        stocks = await self.analyzer.screen_stocks_async("市值大于50亿", limit=3)
        
        if not stocks:
            print("无法获取股票数据进行分析")
            return
            
        for stock in stocks:
            print(f"\n分析股票: {stock.symbol} {stock.name}")
            try:
                analysis = await self.analyzer.analyze_stock_async(
                    stock.symbol,
                    progress_callback=lambda msg: print(f"  分析: {msg}")
                )
                
                if analysis:
                    print(f"  当前价格: ¥{analysis.current_price}")
                    print(f"  涨跌幅: {analysis.change_pct:+.2f}%")
                    print(f"  技术评分: {analysis.technical_score}/100")
                    print(f"  投资建议: {analysis.recommendation}")
                    print(f"  RSI: {analysis.rsi}")
                    print(f"  MA5: ¥{analysis.ma5}")
                    print(f"  MA20: ¥{analysis.ma20}")
                else:
                    print("  分析失败")
                    
            except Exception as e:
                print(f"  分析出错: {e}")
    
    def demo_data_management(self):
        """演示数据管理功能"""
        print("\n=== 数据管理演示 ===")
        
        # 测试缓存功能
        print("测试缓存功能...")
        test_data = {"test": "data", "timestamp": "2024-01-01"}
        
        # 设置缓存
        self.data_manager.set_cache("demo_key", test_data, expire_hours=1)
        print("  缓存已设置")
        
        # 获取缓存
        cached_data = self.data_manager.get_cache("demo_key")
        if cached_data:
            print(f"  缓存获取成功: {cached_data}")
        else:
            print("  缓存获取失败")
        
        # 缓存统计
        stats = self.data_manager.get_cache_stats()
        print(f"  缓存统计: {stats}")
        
        # 测试用户配置
        print("\n测试用户配置...")
        config = {
            "theme": "dark",
            "auto_refresh": True,
            "refresh_interval": 30
        }
        
        # 保存各个配置项
        for key, value in config.items():
            self.data_manager.save_user_config(key, value)
        print("  配置已保存")
        
        # 获取配置
        loaded_config = {}
        for key in config.keys():
            loaded_config[key] = self.data_manager.get_user_config(key)
        print(f"  配置加载: {loaded_config}")

class StockAnalysisApp(MDApp if KIVY_AVAILABLE else object):
    """股票分析Kivy应用"""
    
    def __init__(self, **kwargs):
        if KIVY_AVAILABLE:
            super().__init__(**kwargs)
        self.demo = StockAnalysisDemo()
        self.current_stocks = []
        
    def build(self):
        if not KIVY_AVAILABLE:
            return None
            
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"
        
        # 主布局
        main_layout = MDBoxLayout(
            orientation="vertical",
            padding="10dp",
            spacing="10dp"
        )
        
        # 标题
        title = MDLabel(
            text="股票分析Android应用演示",
            theme_text_color="Primary",
            size_hint_y=None,
            height="40dp",
            halign="center"
        )
        main_layout.add_widget(title)
        
        # 筛选输入
        self.rule_input = MDTextField(
            hint_text="输入筛选规则，如：市值大于100亿",
            size_hint_y=None,
            height="40dp"
        )
        main_layout.add_widget(self.rule_input)
        
        # 筛选按钮
        screen_button = MDRaisedButton(
            text="筛选股票",
            size_hint_y=None,
            height="40dp",
            on_release=self.screen_stocks
        )
        main_layout.add_widget(screen_button)
        
        # 进度条
        self.progress_bar = MDProgressBar(
            size_hint_y=None,
            height="4dp"
        )
        main_layout.add_widget(self.progress_bar)
        
        # 结果显示区域
        self.results_layout = MDGridLayout(
            cols=1,
            adaptive_height=True,
            spacing="5dp"
        )
        
        scroll = MDScrollView()
        scroll.add_widget(self.results_layout)
        main_layout.add_widget(scroll)
        
        return main_layout
    
    def screen_stocks(self, instance):
        """筛选股票"""
        if not KIVY_AVAILABLE:
            return
            
        rule_text = self.rule_input.text.strip()
        if not rule_text:
            self.show_dialog("请输入筛选规则")
            return
        
        # 开始筛选
        self.progress_bar.start()
        Clock.schedule_once(lambda dt: self.do_screen_stocks(rule_text), 0.1)
    
    def do_screen_stocks(self, rule_text):
        """执行股票筛选"""
        try:
            # 由于Kivy的限制，这里使用同步版本
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            stocks = loop.run_until_complete(
                self.demo.analyzer.screen_stocks_async(
                    rule_text=rule_text,
                    limit=10,
                    progress_callback=None
                )
            )
            
            loop.close()
            
            # 更新UI
            Clock.schedule_once(lambda dt: self.update_results(stocks), 0)
            
        except Exception as e:
            Clock.schedule_once(lambda dt: self.show_dialog(f"筛选失败: {e}"), 0)
        finally:
            Clock.schedule_once(lambda dt: self.progress_bar.stop(), 0)
    
    def update_results(self, stocks):
        """更新结果显示"""
        if not KIVY_AVAILABLE:
            return
            
        # 清空之前的结果
        self.results_layout.clear_widgets()
        
        if not stocks:
            no_result = MDLabel(
                text="未找到符合条件的股票",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="40dp"
            )
            self.results_layout.add_widget(no_result)
            return
        
        # 显示股票结果
        for stock in stocks:
            card = MDCard(
                size_hint_y=None,
                height="80dp",
                padding="10dp",
                elevation=2
            )
            
            card_layout = MDBoxLayout(
                orientation="vertical",
                spacing="5dp"
            )
            
            # 股票名称和代码
            name_label = MDLabel(
                text=f"{stock.symbol} {stock.name}",
                theme_text_color="Primary",
                size_hint_y=None,
                height="20dp"
            )
            card_layout.add_widget(name_label)
            
            # 价格和涨跌幅
            price_label = MDLabel(
                text=f"¥{stock.current_price} ({stock.change_pct:+.2f}%)",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="20dp"
            )
            card_layout.add_widget(price_label)
            
            # 投资建议
            rec_label = MDLabel(
                text=f"建议: {stock.recommendation} | 评分: {stock.technical_score}",
                theme_text_color="Secondary",
                size_hint_y=None,
                height="20dp"
            )
            card_layout.add_widget(rec_label)
            
            card.add_widget(card_layout)
            self.results_layout.add_widget(card)
    
    def show_dialog(self, message):
        """显示对话框"""
        if not KIVY_AVAILABLE:
            print(message)
            return
            
        dialog = MDDialog(
            text=message,
            buttons=[
                MDRaisedButton(
                    text="确定",
                    on_release=lambda x: dialog.dismiss()
                )
            ]
        )
        dialog.open()

async def run_console_demo():
    """运行控制台演示"""
    print("\n" + "="*50)
    print("股票分析Android应用 - 控制台演示")
    print("="*50)
    
    demo = StockAnalysisDemo()
    
    try:
        # 演示数据管理
        demo.demo_data_management()
        
        # 演示股票筛选
        await demo.demo_stock_screening()
        
        # 演示个股分析
        await demo.demo_stock_analysis()
        
        print("\n" + "="*50)
        print("演示完成！")
        print("="*50)
        
    except Exception as e:
        print(f"演示过程中出错: {e}")
        import traceback
        traceback.print_exc()

def main():
    """主函数"""
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        if KIVY_AVAILABLE:
            print("启动GUI模式...")
            app = StockAnalysisApp()
            app.run()
        else:
            print("Kivy未安装，无法启动GUI模式")
            print("请运行: pip install kivy kivymd")
    else:
        print("启动控制台演示模式...")
        print("提示: 使用 --gui 参数启动图形界面")
        asyncio.run(run_console_demo())

if __name__ == "__main__":
    main()