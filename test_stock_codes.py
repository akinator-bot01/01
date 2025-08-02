#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试正确的股票代码格式
"""

import baostock as bs
import pandas as pd

def test_stock_codes():
    """测试不同的股票代码格式"""
    print("=== 测试BaoStock股票代码格式 ===")
    
    # 登录BaoStock
    lg = bs.login()
    if lg.error_code != '0':
        print(f"登录失败: {lg.error_msg}")
        return
    
    print("✅ BaoStock登录成功")
    
    # 测试不同的股票代码格式
    test_codes = [
        'sz.000001',  # 平安银行
        'sh.600000',  # 浦发银行
        'sz.000002',  # 万科A
        'sh.600036',  # 招商银行
        'sz.300015',  # 爱尔眼科
    ]
    
    for code in test_codes:
        print(f"\n测试股票代码: {code}")
        
        # 测试获取历史数据
        rs = bs.query_history_k_data_plus(
            code,
            "date,code,open,high,low,close,volume,amount,pctChg",
            start_date='2024-12-01', end_date='2024-12-31',
            frequency="d", adjustflag="3"
        )
        
        if rs.error_code == '0':
            data_list = []
            while rs.next():
                data_list.append(rs.get_row_data())
            
            if data_list:
                df = pd.DataFrame(data_list, columns=rs.fields)
                print(f"   ✅ 成功获取 {len(df)} 条数据")
                if not df.empty:
                    latest = df.iloc[-1]
                    print(f"   最新收盘价: {latest['close']}")
                    print(f"   最新涨跌幅: {latest['pctChg']}%")
            else:
                print(f"   ⚠️  代码有效但无数据")
        else:
            print(f"   ❌ 错误: {rs.error_msg}")
    
    # 测试获取股票基本信息
    print("\n=== 测试获取股票基本信息 ===")
    rs = bs.query_stock_basic(code_name="平安银行")
    if rs.error_code == '0':
        stock_list = []
        while rs.next():
            stock_list.append(rs.get_row_data())
        
        if stock_list:
            df = pd.DataFrame(stock_list, columns=rs.fields)
            print("找到的股票:")
            for _, row in df.iterrows():
                print(f"   {row['code']} - {row['code_name']}")
    
    # 登出
    bs.logout()
    print("\n✅ BaoStock登出成功")

if __name__ == "__main__":
    test_stock_codes()