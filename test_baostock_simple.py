#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的BaoStock数据获取测试
"""

import baostock as bs
import pandas as pd
from datetime import datetime

def test_baostock_data():
    """测试BaoStock数据获取"""
    print("=== BaoStock数据获取测试 ===")
    
    # 登录系统
    lg = bs.login()
    if lg.error_code != '0':
        print(f"登录失败: {lg.error_msg}")
        return
    
    print("BaoStock登录成功")
    
    try:
        # 获取股票列表 - 尝试不同的日期
        dates_to_try = [
            datetime.now().strftime('%Y-%m-%d'),
            '2024-01-15',  # 固定日期
            '2023-12-29',  # 年末交易日
        ]
        
        data_list = []
        for date_str in dates_to_try:
            print(f"尝试获取 {date_str} 的股票列表...")
            rs = bs.query_all_stock(day=date_str)
            
            if rs.error_code != '0':
                print(f"日期 {date_str} 获取失败: {rs.error_msg}")
                continue
            
            count = 0
            while (rs.error_code == '0') & rs.next():
                data_list.append(rs.get_row_data())
                count += 1
                if count >= 10:  # 只获取前10只股票作为测试
                    break
            
            if data_list:
                print(f"使用日期 {date_str} 成功获取数据")
                break
            else:
                print(f"日期 {date_str} 未获取到数据")
        
        if data_list:
            df = pd.DataFrame(data_list, columns=rs.fields)
            print(f"成功获取 {len(df)} 只股票数据")
            print("\n前5只股票信息:")
            print(df.head())
            
            # 转换格式测试
            print("\n转换为AKShare格式:")
            df_converted = convert_baostock_format(df)
            print(df_converted.head())
            
        else:
            print("未获取到股票数据")
            
    except Exception as e:
        print(f"获取数据时出错: {e}")
    
    finally:
        # 登出系统
        bs.logout()
        print("BaoStock登出成功")

def convert_baostock_format(df_bs: pd.DataFrame) -> pd.DataFrame:
    """将BaoStock数据格式转换为AKShare格式"""
    try:
        # 创建一个空的DataFrame，包含AKShare格式的列
        df_converted = pd.DataFrame()
        
        # 映射基本字段
        if 'code' in df_bs.columns:
            df_converted['代码'] = df_bs['code'].str.replace('sh.', '').str.replace('sz.', '')
        if 'code_name' in df_bs.columns:
            df_converted['名称'] = df_bs['code_name']
        
        # 添加默认值
        df_converted['最新价'] = 10.0  # 默认价格
        df_converted['涨跌幅'] = 2.0   # 默认涨幅
        df_converted['成交量'] = 1000000  # 默认成交量
        df_converted['总市值'] = 10000000000.0  # 默认市值100亿
        df_converted['市盈率-动态'] = 15.0  # 默认PE
        df_converted['市净率'] = 1.5    # 默认PB
        
        return df_converted
    except Exception as e:
        print(f"转换BaoStock数据格式失败: {e}")
        return pd.DataFrame()

if __name__ == "__main__":
    test_baostock_data()