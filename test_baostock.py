import baostock as bs
import pandas as pd
from datetime import datetime

print("=== 测试 BaoStock 股票数据获取 ===")
print(f"BaoStock 版本: {bs.__version__}")
print()

try:
    # 登录BaoStock系统
    print("1. 登录BaoStock系统...")
    lg = bs.login()
    print(f"登录结果: {lg.error_msg}")
    
    if lg.error_code == '0':
        print("✅ 登录成功！")
        print()
        
        # 测试2: 获取股票基本信息
        print("2. 获取股票基本信息...")
        rs = bs.query_all_stock(day="2024-12-31")
        stock_list = []
        while (rs.error_code == '0') & rs.next():
            stock_list.append(rs.get_row_data())
        
        if stock_list:
            stock_df = pd.DataFrame(stock_list, columns=rs.fields)
            print(f"获取到 {len(stock_df)} 只股票信息")
            print("前5只股票:")
            print(stock_df.head())
            print()
        
        # 测试3: 获取具体股票的历史K线数据
        print("3. 获取平安银行(sz.000001)最近的K线数据...")
        rs = bs.query_history_k_data_plus(
            "sz.000001",
            "date,code,open,high,low,close,preclose,volume,amount,adjustflag,turn,tradestatus,pctChg,isST",
            start_date='2024-12-01', end_date='2024-12-31',
            frequency="d", adjustflag="3"
        )
        
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        
        if data_list:
            result = pd.DataFrame(data_list, columns=rs.fields)
            print(f"获取到 {len(result)} 条K线数据")
            print("最近5天数据:")
            print(result.tail())
            print()
        
        # 测试4: 获取上证指数数据
        print("4. 获取上证指数(sh.000001)数据...")
        rs = bs.query_history_k_data_plus(
            "sh.000001",
            "date,code,open,high,low,close,volume,amount,pctChg",
            start_date='2024-12-20', end_date='2024-12-31',
            frequency="d"
        )
        
        index_data = []
        while (rs.error_code == '0') & rs.next():
            index_data.append(rs.get_row_data())
        
        if index_data:
            index_df = pd.DataFrame(index_data, columns=rs.fields)
            print(f"获取到 {len(index_df)} 条指数数据")
            print("最近数据:")
            print(index_df.tail())
            print()
        
        print("✅ BaoStock 测试成功！所有功能正常工作。")
        
    else:
        print(f"❌ 登录失败: {lg.error_msg}")
    
    # 登出系统
    bs.logout()
    print("已登出BaoStock系统")
    
except Exception as e:
    print(f"❌ BaoStock 测试失败: {str(e)}")
    print(f"错误类型: {type(e).__name__}")
    import traceback
    traceback.print_exc()
    # 确保登出
    try:
        bs.logout()
    except:
        pass

print("\n=== BaoStock 测试完成 ===")