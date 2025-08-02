import akshare as ak
import pandas as pd
from datetime import datetime

print("=== 测试 AKShare 股票数据获取 ===")
print(f"AKShare 版本: {ak.__version__}")
print()

try:
    # 测试1: 获取A股实时行情数据
    print("1. 获取A股实时行情数据（前10只股票）...")
    stock_zh_a_spot_em_df = ak.stock_zh_a_spot_em()
    print(f"获取到 {len(stock_zh_a_spot_em_df)} 只股票数据")
    print("前5只股票信息:")
    print(stock_zh_a_spot_em_df.head())
    print()
    
    # 测试2: 获取具体股票的历史数据
    print("2. 获取平安银行(000001)最近30天的历史数据...")
    stock_zh_a_hist_df = ak.stock_zh_a_hist(symbol="000001", period="daily", start_date="20241201", end_date="20241231", adjust="")
    print(f"获取到 {len(stock_zh_a_hist_df)} 条历史数据")
    if len(stock_zh_a_hist_df) > 0:
        print("最近5天数据:")
        print(stock_zh_a_hist_df.tail())
    print()
    
    # 测试3: 获取上证指数数据
    print("3. 获取上证指数最近10天数据...")
    index_zh_a_hist_df = ak.index_zh_a_hist(symbol="000001", period="daily", start_date="20241220", end_date="20241231")
    print(f"获取到 {len(index_zh_a_hist_df)} 条指数数据")
    if len(index_zh_a_hist_df) > 0:
        print("最近数据:")
        print(index_zh_a_hist_df.tail())
    print()
    
    print("✅ AKShare 测试成功！所有功能正常工作。")
    
except Exception as e:
    print(f"❌ AKShare 测试失败: {str(e)}")
    print(f"错误类型: {type(e).__name__}")
    import traceback
    traceback.print_exc()

print("\n=== AKShare 测试完成 ===")