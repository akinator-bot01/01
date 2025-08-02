#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试BaoStock基本功能
"""

import baostock as bs
import pandas as pd
from datetime import datetime

def debug_baostock():
    """调试BaoStock基本功能"""
    print("=== 调试BaoStock基本功能 ===")
    
    # 登录
    print("\n1. 登录BaoStock")
    lg = bs.login()
    print(f"登录结果: error_code={lg.error_code}, error_msg={lg.error_msg}")
    
    if lg.error_code != '0':
        print("登录失败，退出")
        return
    
    # 测试获取股票列表
    print("\n2. 测试获取股票列表")
    today = datetime.now().strftime('%Y-%m-%d')
    print(f"查询日期: {today}")
    
    try:
        rs = bs.query_all_stock(day=today)
        print(f"查询结果: error_code={rs.error_code}, error_msg={rs.error_msg}")
        
        if rs.error_code == '0':
            print(f"字段列表: {rs.fields}")
            
            stock_list = []
            count = 0
            while rs.next() and count < 10:  # 只取前10条
                stock_list.append(rs.get_row_data())
                count += 1
            
            if stock_list:
                df = pd.DataFrame(stock_list, columns=rs.fields)
                print(f"成功获取 {len(df)} 条股票数据")
                print("前5条数据:")
                print(df.head())
            else:
                print("未获取到股票数据")
        else:
            print(f"查询失败: {rs.error_msg}")
    except Exception as e:
        print(f"异常: {e}")
    
    # 测试获取历史数据
    print("\n3. 测试获取历史数据")
    try:
        rs = bs.query_history_k_data_plus(
            "sh.600000",
            "date,code,open,high,low,close,preclose,volume,amount,pctChg",
            start_date='2024-01-01', end_date='2024-01-31',
            frequency="d", adjustflag="3"
        )
        print(f"查询结果: error_code={rs.error_code}, error_msg={rs.error_msg}")
        
        if rs.error_code == '0':
            data_list = []
            while rs.next():
                data_list.append(rs.get_row_data())
            
            if data_list:
                df = pd.DataFrame(data_list, columns=rs.fields)
                print(f"成功获取 {len(df)} 条历史数据")
                print("前5条数据:")
                print(df.head())
            else:
                print("未获取到历史数据")
        else:
            print(f"查询失败: {rs.error_msg}")
    except Exception as e:
        print(f"异常: {e}")
    
    # 登出
    print("\n4. 登出BaoStock")
    bs.logout()
    print("登出完成")

if __name__ == "__main__":
    debug_baostock()