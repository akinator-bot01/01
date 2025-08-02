#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android股票分析器
适配移动端环境的股票分析功能
"""

import asyncio
import threading
from typing import Dict, List, Optional, Any, Callable
from datetime import datetime, timedelta
import json
import time
import pandas as pd
import numpy as np
from dataclasses import dataclass

# 导入数据管理器
from android_data_manager import get_data_manager

# 尝试导入原有模块
try:
    from stock_analyzer import StockAnalyzer, StockData, BaoStockProvider, TechnicalAnalyzer
    from enhanced_nlp_parser import EnhancedNLPParser
    HAS_ORIGINAL_MODULES = True
except ImportError:
    HAS_ORIGINAL_MODULES = False
    print("原有模块不可用，使用模拟数据")

@dataclass
class AndroidStockData:
    """Android版股票数据结构"""
    symbol: str
    name: str
    current_price: float
    change_pct: float
    volume: int
    market_cap: float
    pe_ratio: float
    pb_ratio: float
    turnover_rate: float = 0.0
    rsi: float = 0.0
    ma5: float = 0.0
    ma20: float = 0.0
    technical_score: int = 0  # 技术评分 0-100
    recommendation: str = "观望"  # 投资建议

class NetworkManager:
    """网络管理器"""
    
    def __init__(self):
        self.is_connected = True
        self.last_check_time = 0
        self.check_interval = 30  # 30秒检查一次
    
    def check_network(self) -> bool:
        """检查网络连接"""
        current_time = time.time()
        if current_time - self.last_check_time < self.check_interval:
            return self.is_connected
        
        try:
            import urllib.request
            urllib.request.urlopen('http://www.baidu.com', timeout=5)
            self.is_connected = True
        except:
            self.is_connected = False
        
        self.last_check_time = current_time
        return self.is_connected
    
    def is_network_available(self) -> bool:
        """网络是否可用"""
        return self.check_network()

class MockDataGenerator:
    """模拟数据生成器"""
    
    def __init__(self):
        self.stock_names = [
            "平安银行", "万科A", "中国平安", "招商银行", "贵州茅台",
            "五粮液", "格力电器", "美的集团", "中兴通讯", "海康威视",
            "立讯精密", "宁德时代", "比亚迪", "东方财富", "药明康德",
            "迈瑞医疗", "爱尔眼科", "恒瑞医药", "智飞生物", "泰格医药",
            "三一重工", "中联重科", "徐工机械", "潍柴动力", "上汽集团",
            "长城汽车", "广汽集团", "吉利汽车", "蔚来汽车", "小鹏汽车",
            "理想汽车", "特斯拉", "苹果公司", "微软公司", "谷歌公司",
            "亚马逊", "脸书", "阿里巴巴", "腾讯控股", "京东集团",
            "百度公司", "网易公司", "新浪公司", "搜狐公司", "携程网",
            "美团点评", "滴滴出行", "字节跳动", "快手科技", "拼多多"
        ]
        
        self.industries = [
            "银行", "房地产", "保险", "白酒", "家电",
            "通信设备", "安防", "电子", "新能源", "汽车",
            "医药", "机械", "互联网", "游戏", "电商"
        ]
    
    def generate_stock_list(self, count: int = 50) -> List[AndroidStockData]:
        """生成模拟股票列表"""
        import random
        
        stocks = []
        for i in range(count):
            # 生成股票代码
            if i < 25:
                symbol = f"{600000 + i:06d}"  # 沪市
            else:
                symbol = f"{1 + i - 25:06d}"  # 深市
            
            # 随机选择股票名称
            name = random.choice(self.stock_names)
            if name in [s.name for s in stocks]:  # 避免重复
                name = f"{name}{i+1}"
            
            # 生成随机但合理的数据
            current_price = round(random.uniform(5, 100), 2)
            change_pct = round(random.uniform(-10, 10), 2)
            volume = random.randint(1000000, 100000000)
            market_cap = round(random.uniform(10, 1000), 2)  # 亿元
            pe_ratio = round(random.uniform(5, 50), 2)
            pb_ratio = round(random.uniform(0.5, 5), 2)
            turnover_rate = round(random.uniform(0.1, 10), 2)
            rsi = round(random.uniform(20, 80), 2)
            ma5 = round(current_price * random.uniform(0.95, 1.05), 2)
            ma20 = round(current_price * random.uniform(0.9, 1.1), 2)
            
            # 计算技术评分
            technical_score = self.calculate_technical_score(
                current_price, ma5, ma20, rsi, change_pct
            )
            
            # 生成投资建议
            recommendation = self.generate_recommendation(technical_score, change_pct)
            
            stock = AndroidStockData(
                symbol=symbol,
                name=name,
                current_price=current_price,
                change_pct=change_pct,
                volume=volume,
                market_cap=market_cap * 100000000,  # 转换为元
                pe_ratio=pe_ratio,
                pb_ratio=pb_ratio,
                turnover_rate=turnover_rate,
                rsi=rsi,
                ma5=ma5,
                ma20=ma20,
                technical_score=technical_score,
                recommendation=recommendation
            )
            
            stocks.append(stock)
        
        return stocks
    
    def calculate_technical_score(self, price: float, ma5: float, ma20: float, 
                                 rsi: float, change_pct: float) -> int:
        """计算技术评分"""
        score = 50  # 基础分
        
        # 均线评分
        if price > ma5 > ma20:
            score += 20
        elif price > ma5:
            score += 10
        elif price < ma5 < ma20:
            score -= 20
        elif price < ma5:
            score -= 10
        
        # RSI评分
        if 30 <= rsi <= 70:
            score += 15
        elif rsi > 80:
            score -= 15
        elif rsi < 20:
            score -= 10
        
        # 涨跌幅评分
        if 0 < change_pct <= 5:
            score += 10
        elif change_pct > 5:
            score += 5
        elif change_pct < -5:
            score -= 15
        
        return max(0, min(100, score))
    
    def generate_recommendation(self, technical_score: int, change_pct: float) -> str:
        """生成投资建议"""
        if technical_score >= 80:
            return "强烈推荐"
        elif technical_score >= 70:
            return "推荐"
        elif technical_score >= 60:
            return "谨慎推荐"
        elif technical_score >= 40:
            return "观望"
        elif technical_score >= 30:
            return "谨慎"
        else:
            return "回避"
    
    def generate_historical_data(self, symbol: str, days: int = 60) -> List[Dict]:
        """生成历史数据"""
        import random
        from datetime import datetime, timedelta
        
        data = []
        base_price = random.uniform(10, 50)
        
        for i in range(days):
            date = (datetime.now() - timedelta(days=days-i-1)).strftime('%Y-%m-%d')
            
            # 生成OHLC数据
            change = random.uniform(-0.05, 0.05)  # ±5%变化
            base_price *= (1 + change)
            
            open_price = base_price * random.uniform(0.98, 1.02)
            high_price = max(open_price, base_price) * random.uniform(1.0, 1.05)
            low_price = min(open_price, base_price) * random.uniform(0.95, 1.0)
            close_price = base_price
            
            volume = random.randint(1000000, 50000000)
            amount = volume * close_price
            pct_change = round(change * 100, 2)
            
            data.append({
                'date': date,
                'open': round(open_price, 2),
                'high': round(high_price, 2),
                'low': round(low_price, 2),
                'close': round(close_price, 2),
                'volume': volume,
                'amount': round(amount, 2),
                'pctChg': pct_change
            })
        
        return data

class AndroidStockAnalyzer:
    """Android股票分析器"""
    
    def __init__(self):
        self.data_manager = get_data_manager()
        self.network_manager = NetworkManager()
        self.mock_generator = MockDataGenerator()
        
        # 尝试初始化原有分析器
        if HAS_ORIGINAL_MODULES:
            try:
                self.original_analyzer = StockAnalyzer()
                self.nlp_parser = EnhancedNLPParser()
                self.use_original = True
            except Exception as e:
                print(f"初始化原有分析器失败: {e}")
                self.use_original = False
        else:
            self.use_original = False
        
        print(f"Android分析器初始化完成，使用{'原有模块' if self.use_original else '模拟数据'}")
    
    async def screen_stocks_async(self, rule_text: str, limit: int = 50, 
                                 progress_callback: Optional[Callable] = None) -> List[AndroidStockData]:
        """异步筛选股票"""
        try:
            if progress_callback:
                progress_callback("开始解析规则...")
            
            # 检查缓存
            cache_key = self.data_manager.get_cache_key(
                "screen_stocks", rule=rule_text, limit=limit
            )
            cached_result = self.data_manager.get_cache(cache_key)
            if cached_result:
                if progress_callback:
                    progress_callback("使用缓存数据")
                return [AndroidStockData(**item) for item in cached_result]
            
            if progress_callback:
                progress_callback("获取股票数据...")
            
            # 获取股票数据
            if self.use_original and self.network_manager.is_network_available():
                try:
                    # 使用原有分析器
                    stocks = await self._screen_with_original_analyzer(rule_text, limit, progress_callback)
                except Exception as e:
                    print(f"原有分析器失败，使用模拟数据: {e}")
                    stocks = self._screen_with_mock_data(rule_text, limit, progress_callback)
            else:
                # 使用模拟数据
                stocks = self._screen_with_mock_data(rule_text, limit, progress_callback)
            
            # 缓存结果
            cache_data = [stock.__dict__ for stock in stocks]
            self.data_manager.set_cache(cache_key, cache_data, expire_hours=1)
            
            if progress_callback:
                progress_callback(f"筛选完成，找到{len(stocks)}只股票")
            
            return stocks
            
        except Exception as e:
            print(f"筛选股票失败: {e}")
            if progress_callback:
                progress_callback(f"筛选失败: {str(e)}")
            return []
    
    def screen_stocks(self, rule_text: str, limit: int = 50, 
                     progress_callback: Optional[Callable] = None) -> List[AndroidStockData]:
        """同步筛选股票"""
        try:
            # 在新线程中运行异步函数
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.screen_stocks_async(rule_text, limit, progress_callback)
            )
            loop.close()
            return result
        except Exception as e:
            print(f"同步筛选失败: {e}")
            return []
    
    async def _screen_with_original_analyzer(self, rule_text: str, limit: int, 
                                           progress_callback: Optional[Callable]) -> List[AndroidStockData]:
        """使用原有分析器筛选"""
        try:
            if progress_callback:
                progress_callback("使用原有分析器...")
            
            # 调用原有分析器
            original_stocks = self.original_analyzer.screen_stocks_by_rule(rule_text, limit)
            
            # 转换为Android格式
            android_stocks = []
            for stock in original_stocks:
                if hasattr(stock, 'symbol'):  # StockData对象
                    android_stock = AndroidStockData(
                        symbol=stock.symbol,
                        name=stock.name,
                        current_price=stock.current_price,
                        change_pct=stock.change_pct,
                        volume=stock.volume,
                        market_cap=stock.market_cap,
                        pe_ratio=stock.pe_ratio,
                        pb_ratio=stock.pb_ratio
                    )
                else:  # 字典格式
                    android_stock = AndroidStockData(
                        symbol=stock.get('symbol', ''),
                        name=stock.get('name', ''),
                        current_price=stock.get('current_price', 0),
                        change_pct=stock.get('change_pct', 0),
                        volume=stock.get('volume', 0),
                        market_cap=stock.get('market_cap', 0),
                        pe_ratio=stock.get('pe_ratio', 0),
                        pb_ratio=stock.get('pb_ratio', 0)
                    )
                
                android_stocks.append(android_stock)
            
            return android_stocks
            
        except Exception as e:
            print(f"原有分析器筛选失败: {e}")
            raise e
    
    def _screen_with_mock_data(self, rule_text: str, limit: int, 
                              progress_callback: Optional[Callable]) -> List[AndroidStockData]:
        """使用模拟数据筛选"""
        try:
            if progress_callback:
                progress_callback("生成模拟数据...")
            
            # 生成模拟股票列表
            all_stocks = self.mock_generator.generate_stock_list(limit * 2)
            
            if progress_callback:
                progress_callback("应用筛选规则...")
            
            # 简单的规则匹配
            filtered_stocks = self._apply_simple_rules(all_stocks, rule_text)
            
            # 限制结果数量
            return filtered_stocks[:limit]
            
        except Exception as e:
            print(f"模拟数据筛选失败: {e}")
            return []
    
    def _apply_simple_rules(self, stocks: List[AndroidStockData], rule_text: str) -> List[AndroidStockData]:
        """应用简单筛选规则"""
        filtered = []
        rule_lower = rule_text.lower()
        
        for stock in stocks:
            match = True
            
            # 价格规则
            if "股价大于" in rule_text or "价格大于" in rule_text:
                import re
                price_match = re.search(r'(?:股价|价格)大于(\d+(?:\.\d+)?)(?:元)?', rule_text)
                if price_match:
                    min_price = float(price_match.group(1))
                    if stock.current_price <= min_price:
                        match = False
            
            # 涨幅规则
            if "涨幅大于" in rule_text:
                import re
                change_match = re.search(r'涨幅大于(\d+(?:\.\d+)?)%?', rule_text)
                if change_match:
                    min_change = float(change_match.group(1))
                    if stock.change_pct <= min_change:
                        match = False
            
            # 市值规则
            if "市值大于" in rule_text:
                import re
                cap_match = re.search(r'市值大于(\d+(?:\.\d+)?)(?:亿)?', rule_text)
                if cap_match:
                    min_cap = float(cap_match.group(1)) * 100000000  # 转换为元
                    if stock.market_cap <= min_cap:
                        match = False
            
            # PE规则
            if "PE小于" in rule_text or "市盈率小于" in rule_text:
                import re
                pe_match = re.search(r'(?:PE|市盈率)小于(\d+(?:\.\d+)?)', rule_text)
                if pe_match:
                    max_pe = float(pe_match.group(1))
                    if stock.pe_ratio >= max_pe:
                        match = False
            
            # RSI规则
            if "rsi" in rule_lower:
                if "rsi大于" in rule_text:
                    import re
                    rsi_match = re.search(r'rsi大于(\d+)', rule_text, re.IGNORECASE)
                    if rsi_match:
                        min_rsi = float(rsi_match.group(1))
                        if stock.rsi <= min_rsi:
                            match = False
                
                if "rsi在" in rule_text and "之间" in rule_text:
                    import re
                    rsi_range_match = re.search(r'rsi在(\d+)(?:到|至|-|~)(\d+)(?:之间)?', rule_text, re.IGNORECASE)
                    if rsi_range_match:
                        min_rsi = float(rsi_range_match.group(1))
                        max_rsi = float(rsi_range_match.group(2))
                        if not (min_rsi <= stock.rsi <= max_rsi):
                            match = False
            
            if match:
                filtered.append(stock)
        
        # 按技术评分排序
        filtered.sort(key=lambda x: x.technical_score, reverse=True)
        return filtered
    
    async def analyze_stock_async(self, symbol: str, days: int = 60, 
                                 progress_callback: Optional[Callable] = None) -> Optional[Dict]:
        """异步分析个股"""
        try:
            if progress_callback:
                progress_callback(f"开始分析{symbol}...")
            
            # 检查缓存
            cache_key = self.data_manager.get_cache_key(
                "analyze_stock", symbol=symbol, days=days
            )
            cached_result = self.data_manager.get_cache(cache_key)
            if cached_result:
                if progress_callback:
                    progress_callback("使用缓存数据")
                return cached_result
            
            if progress_callback:
                progress_callback("获取历史数据...")
            
            # 获取历史数据
            if self.use_original and self.network_manager.is_network_available():
                try:
                    historical_data = await self._get_historical_data_original(symbol, days)
                except Exception as e:
                    print(f"获取真实数据失败，使用模拟数据: {e}")
                    historical_data = self.mock_generator.generate_historical_data(symbol, days)
            else:
                historical_data = self.mock_generator.generate_historical_data(symbol, days)
            
            if progress_callback:
                progress_callback("计算技术指标...")
            
            # 计算技术指标
            analysis_result = self._calculate_technical_indicators(historical_data)
            analysis_result['symbol'] = symbol
            analysis_result['historical_data'] = historical_data
            
            # 缓存结果
            self.data_manager.set_cache(cache_key, analysis_result, expire_hours=2)
            
            if progress_callback:
                progress_callback("分析完成")
            
            return analysis_result
            
        except Exception as e:
            print(f"分析股票失败: {e}")
            if progress_callback:
                progress_callback(f"分析失败: {str(e)}")
            return None
    
    def analyze_stock(self, symbol: str, days: int = 60, 
                     progress_callback: Optional[Callable] = None) -> Optional[Dict]:
        """同步分析个股"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                self.analyze_stock_async(symbol, days, progress_callback)
            )
            loop.close()
            return result
        except Exception as e:
            print(f"同步分析失败: {e}")
            return None
    
    async def _get_historical_data_original(self, symbol: str, days: int) -> List[Dict]:
        """使用原有分析器获取历史数据"""
        try:
            # 调用原有分析器获取历史数据
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            provider = BaoStockProvider()
            df = provider.get_historical_data(symbol, start_date, end_date)
            
            if df.empty:
                raise Exception("未获取到历史数据")
            
            # 转换为字典列表
            data = []
            for _, row in df.iterrows():
                data.append({
                    'date': row.get('date', ''),
                    'open': float(row.get('open', 0)),
                    'high': float(row.get('high', 0)),
                    'low': float(row.get('low', 0)),
                    'close': float(row.get('close', 0)),
                    'volume': int(row.get('volume', 0)),
                    'amount': float(row.get('amount', 0)),
                    'pctChg': float(row.get('pctChg', 0))
                })
            
            return data
            
        except Exception as e:
            print(f"获取原始历史数据失败: {e}")
            raise e
    
    def _calculate_technical_indicators(self, historical_data: List[Dict]) -> Dict:
        """计算技术指标"""
        try:
            if not historical_data:
                return {}
            
            # 转换为pandas DataFrame
            df = pd.DataFrame(historical_data)
            df['close'] = pd.to_numeric(df['close'], errors='coerce')
            df['high'] = pd.to_numeric(df['high'], errors='coerce')
            df['low'] = pd.to_numeric(df['low'], errors='coerce')
            df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
            
            # 计算移动平均线
            df['ma5'] = df['close'].rolling(window=5).mean()
            df['ma10'] = df['close'].rolling(window=10).mean()
            df['ma20'] = df['close'].rolling(window=20).mean()
            
            # 计算RSI
            delta = df['close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
            rs = gain / loss
            df['rsi'] = 100 - (100 / (1 + rs))
            
            # 计算MACD
            ema12 = df['close'].ewm(span=12).mean()
            ema26 = df['close'].ewm(span=26).mean()
            df['macd'] = ema12 - ema26
            df['macd_signal'] = df['macd'].ewm(span=9).mean()
            df['macd_histogram'] = df['macd'] - df['macd_signal']
            
            # 获取最新值
            latest = df.iloc[-1]
            
            result = {
                'current_price': float(latest['close']),
                'ma5': float(latest['ma5']) if not pd.isna(latest['ma5']) else 0,
                'ma10': float(latest['ma10']) if not pd.isna(latest['ma10']) else 0,
                'ma20': float(latest['ma20']) if not pd.isna(latest['ma20']) else 0,
                'rsi': float(latest['rsi']) if not pd.isna(latest['rsi']) else 50,
                'macd': float(latest['macd']) if not pd.isna(latest['macd']) else 0,
                'macd_signal': float(latest['macd_signal']) if not pd.isna(latest['macd_signal']) else 0,
                'volume': int(latest['volume']),
                'change_pct': float(latest.get('pctChg', 0))
            }
            
            # 生成分析报告
            result['analysis_report'] = self._generate_analysis_report(result)
            
            return result
            
        except Exception as e:
            print(f"计算技术指标失败: {e}")
            return {}
    
    def _generate_analysis_report(self, indicators: Dict) -> str:
        """生成分析报告"""
        try:
            current_price = indicators.get('current_price', 0)
            ma5 = indicators.get('ma5', 0)
            ma20 = indicators.get('ma20', 0)
            rsi = indicators.get('rsi', 50)
            change_pct = indicators.get('change_pct', 0)
            
            report = f"""📊 技术分析报告

💰 价格信息：
• 当前价格: {current_price:.2f}元
• 今日涨跌: {change_pct:+.2f}%
• 5日均线: {ma5:.2f}元
• 20日均线: {ma20:.2f}元

📈 技术指标：
• RSI: {rsi:.2f} {'(超买)' if rsi > 70 else '(超卖)' if rsi < 30 else '(正常)'}
• 均线趋势: {'多头排列' if current_price > ma5 > ma20 else '空头排列' if current_price < ma5 < ma20 else '震荡整理'}

💡 投资建议：
"""
            
            # 生成投资建议
            if rsi > 80 or change_pct > 9:
                report += "• ⚠️ 风险较高，建议谨慎操作"
            elif rsi < 20 and change_pct < -5:
                report += "• 💡 可能存在超跌反弹机会"
            elif 30 <= rsi <= 70 and current_price > ma5:
                report += "• ✅ 技术面相对健康，可适当关注"
            else:
                report += "• 📊 建议继续观望，等待更好时机"
            
            return report
            
        except Exception as e:
            print(f"生成分析报告失败: {e}")
            return "分析报告生成失败"
    
    def get_cache_stats(self) -> Dict:
        """获取缓存统计"""
        return self.data_manager.get_cache_stats()
    
    def clear_cache(self) -> bool:
        """清空缓存"""
        return self.data_manager.clear_all_cache()

# 全局分析器实例
_analyzer = None

def get_analyzer() -> AndroidStockAnalyzer:
    """获取全局分析器实例"""
    global _analyzer
    if _analyzer is None:
        _analyzer = AndroidStockAnalyzer()
    return _analyzer