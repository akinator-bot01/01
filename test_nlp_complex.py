#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自然语言处理模块复杂描述测试
测试AIRuleParser对复杂自然语言描述的理解能力
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import AIRuleParser

def test_complex_descriptions():
    """测试复杂的自然语言描述"""
    parser = AIRuleParser()
    
    # 定义复杂的测试用例
    test_cases = [
        # 基础组合条件
        "股价大于10元且涨幅大于3%",
        "市值大于50亿且PE小于30",
        
        # 复杂的多条件组合
        "股价在15到50元之间且涨幅大于5%且成交量大于100万手",
        "市值大于100亿且PE小于20且PB小于3且涨幅大于2%",
        
        # 技术指标组合
        "RSI在30到70之间且股价站上20日均线且涨幅大于1%",
        "股价突破5日均线且成交量大于平均成交量2倍且涨幅小于8%",
        
        # 复杂的中文表达
        "寻找市值超过200亿元的大盘股，要求市盈率低于25倍，市净率小于2倍",
        "筛选股价高于20元但低于100元的中价股，涨幅要超过3个百分点",
        
        # 包含否定和限制的表达
        "股价大于5元但小于30元，涨幅大于2%但小于9%，避免ST股票",
        "市值超过10亿的非ST股票，PE小于50且大于5，近期有放量",
        
        # 时间和趋势相关
        "连续3天上涨且每天涨幅都大于2%的股票",
        "近期创新高且成交量放大的优质股票",
        
        # 行业和概念相关（虽然系统可能不支持，但测试解析能力）
        "科技股中市值大于50亿且PE小于30的标的",
        "新能源概念股票，要求涨幅大于5%且成交量活跃",
        
        # 复杂的数值表达
        "股价介于十五元到五十元之间，市值超过一百亿",
        "涨幅在百分之三到百分之八之间的活跃股票",
        
        # 模糊和口语化表达
        "找一些不错的股票，价格不要太高，涨得还可以",
        "帮我选择一些有潜力的中小盘股票，最好是最近表现不错的",
        
        # 包含特殊符号和格式
        "股价>10元 && 涨幅>3% && 市值>50亿",
        "PE<30 & PB<2 & 涨幅>2%",
    ]
    
    print("=" * 80)
    print("🧠 自然语言处理模块复杂描述测试")
    print("=" * 80)
    
    success_count = 0
    total_count = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 测试用例 {i}: {test_case}")
        print("-" * 60)
        
        try:
            # 解析规则
            result = parser.parse_rule(test_case)
            
            # 显示解析结果
            print(f"✅ 解析成功")
            print(f"📋 原始文本: {result['original_text']}")
            print(f"🔗 逻辑关系: {result['logic']}")
            print(f"📊 识别条件数: {len(result['conditions'])}")
            
            if result['conditions']:
                print("🎯 识别到的条件:")
                for j, condition in enumerate(result['conditions'], 1):
                    field = condition.get('field', 'unknown')
                    operator = condition.get('operator', 'unknown')
                    value = condition.get('value', 'unknown')
                    print(f"   {j}. 字段: {field}, 操作符: {operator}, 值: {value}")
                success_count += 1
            else:
                print("⚠️  未识别到任何有效条件")
                
        except Exception as e:
            print(f"❌ 解析失败: {str(e)}")
    
    print("\n" + "=" * 80)
    print(f"📈 测试总结")
    print(f"总测试用例: {total_count}")
    print(f"成功解析: {success_count}")
    print(f"成功率: {success_count/total_count*100:.1f}%")
    
    if success_count == total_count:
        print("🎉 所有测试用例都成功解析！")
    elif success_count >= total_count * 0.8:
        print("✅ 大部分测试用例成功解析，系统表现良好")
    elif success_count >= total_count * 0.6:
        print("⚠️  部分测试用例成功解析，系统需要改进")
    else:
        print("❌ 多数测试用例解析失败，系统需要大幅改进")
    
    print("=" * 80)

def test_edge_cases():
    """测试边界情况和异常输入"""
    parser = AIRuleParser()
    
    edge_cases = [
        "",  # 空字符串
        "   ",  # 只有空格
        "随便说点什么",  # 无关内容
        "股价",  # 不完整的条件
        "大于10",  # 缺少主语
        "股价大于",  # 缺少数值
        "股价大于abc元",  # 非数字值
        "股价大于-10元",  # 负数
        "股价大于999999元",  # 极大值
    ]
    
    print("\n🔍 边界情况测试")
    print("-" * 40)
    
    for case in edge_cases:
        print(f"\n测试: '{case}'")
        try:
            result = parser.parse_rule(case)
            condition_count = len(result['conditions'])
            print(f"结果: 识别到 {condition_count} 个条件")
        except Exception as e:
            print(f"异常: {str(e)}")

if __name__ == "__main__":
    test_complex_descriptions()
    test_edge_cases()