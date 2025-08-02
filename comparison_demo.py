import akshare as ak
import baostock as bs
import pandas as pd
import time
from datetime import datetime

print("=== AKShare vs BaoStock 功能对比演示 ===")
print()

def test_akshare():
    print("📊 AKShare 测试结果:")
    print("-" * 50)
    
    start_time = time.time()
    
    try:
        # 获取实时行情
        print("1. 实时行情数据获取:")
        stock_data = ak.stock_zh_a_spot_em()
        print(f"   ✅ 成功获取 {len(stock_data)} 只股票的实时数据")
        print(f"   📈 包含字段: {', '.join(stock_data.columns[:5])}...")
        
        # 获取历史数据
        print("\n2. 历史数据获取 (平安银行):")
        hist_data = ak.stock_zh_a_hist(symbol="000001", period="daily", start_date="20241201", end_date="20241231")
        print(f"   ✅ 成功获取 {len(hist_data)} 条历史数据")
        print(f"   📊 最新收盘价: {hist_data.iloc[-1]['收盘']} 元")
        
        # 获取指数数据
        print("\n3. 指数数据获取 (上证指数):")
        index_data = ak.index_zh_a_hist(symbol="000001", period="daily", start_date="20241220")
        print(f"   ✅ 成功获取 {len(index_data)} 条指数数据")
        print(f"   📈 最新指数点位: {index_data.iloc[-1]['收盘']:.2f}")
        
        elapsed_time = time.time() - start_time
        print(f"\n⏱️  总耗时: {elapsed_time:.2f} 秒")
        print("🎯 优势: 无需注册，数据丰富，接口简单")
        return True
        
    except Exception as e:
        print(f"   ❌ 测试失败: {str(e)}")
        return False

def test_baostock():
    print("\n📊 BaoStock 测试结果:")
    print("-" * 50)
    
    start_time = time.time()
    
    try:
        # 登录
        lg = bs.login()
        if lg.error_code != '0':
            print(f"   ❌ 登录失败: {lg.error_msg}")
            return False
        
        print("1. 系统登录:")
        print("   ✅ 登录成功")
        
        # 获取股票列表
        print("\n2. 股票列表获取:")
        rs = bs.query_all_stock(day="2024-12-31")
        stock_count = 0
        while (rs.error_code == '0') & rs.next():
            stock_count += 1
        print(f"   ✅ 成功获取 {stock_count} 只股票信息")
        
        # 获取历史K线数据
        print("\n3. 历史K线数据 (平安银行):")
        rs = bs.query_history_k_data_plus(
            "sz.000001",
            "date,code,open,high,low,close,volume,amount,pctChg",
            start_date='2024-12-01', end_date='2024-12-31',
            frequency="d", adjustflag="3"
        )
        
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        
        if data_list:
            result = pd.DataFrame(data_list, columns=rs.fields)
            print(f"   ✅ 成功获取 {len(result)} 条K线数据")
            print(f"   📊 最新收盘价: {result.iloc[-1]['close']} 元")
        
        # 获取指数数据
        print("\n4. 指数数据获取 (上证指数):")
        rs = bs.query_history_k_data_plus(
            "sh.000001",
            "date,code,open,high,low,close,pctChg",
            start_date='2024-12-20', end_date='2024-12-31',
            frequency="d"
        )
        
        index_data = []
        while (rs.error_code == '0') & rs.next():
            index_data.append(rs.get_row_data())
        
        if index_data:
            index_df = pd.DataFrame(index_data, columns=rs.fields)
            print(f"   ✅ 成功获取 {len(index_df)} 条指数数据")
            print(f"   📈 最新指数点位: {index_df.iloc[-1]['close']}")
        
        bs.logout()
        elapsed_time = time.time() - start_time
        print(f"\n⏱️  总耗时: {elapsed_time:.2f} 秒")
        print("🎯 优势: 数据稳定，历史悠久，适合入门")
        return True
        
    except Exception as e:
        print(f"   ❌ 测试失败: {str(e)}")
        try:
            bs.logout()
        except:
            pass
        return False

# 执行测试
akshare_success = test_akshare()
baostock_success = test_baostock()

print("\n" + "=" * 60)
print("📋 测试总结报告")
print("=" * 60)

print(f"AKShare:   {'✅ 可用' if akshare_success else '❌ 不可用'}")
print(f"BaoStock:  {'✅ 可用' if baostock_success else '❌ 不可用'}")

if akshare_success and baostock_success:
    print("\n🎉 两个库都可以成功获取股票数据！")
    print("\n📊 选择建议:")
    print("• AKShare: 适合需要实时数据和丰富接口的用户")
    print("• BaoStock: 适合初学者和需要稳定历史数据的用户")
elif akshare_success:
    print("\n✅ 推荐使用 AKShare")
elif baostock_success:
    print("\n✅ 推荐使用 BaoStock")
else:
    print("\n❌ 两个库都无法正常工作，请检查网络连接")

print("\n=== 测试完成 ===")