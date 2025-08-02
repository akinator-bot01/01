#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自然语言处理能力分析报告
详细分析AIRuleParser的优势和不足
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import AIRuleParser

def analyze_nlp_capabilities():
    """分析自然语言处理能力"""
    parser = AIRuleParser()
    
    print("=" * 80)
    print("🔍 自然语言处理能力深度分析")
    print("=" * 80)
    
    # 分类测试用例
    test_categories = {
        "✅ 基础条件识别": [
            "股价大于10元",
            "涨幅大于3%",
            "市值大于50亿",
            "PE小于30",
        ],
        
        "✅ 简单组合条件": [
            "股价大于10元且涨幅大于3%",
            "市值大于50亿且PE小于30",
        ],
        
        "⚠️ 复杂组合条件": [
            "股价在15到50元之间且涨幅大于5%且成交量大于100万手",
            "市值大于100亿且PE小于20且PB小于3且涨幅大于2%",
        ],
        
        "❌ 自然语言描述": [
            "寻找市值超过200亿元的大盘股，要求市盈率低于25倍，市净率小于2倍",
            "筛选股价高于20元但低于100元的中价股，涨幅要超过3个百分点",
        ],
        
        "❌ 口语化表达": [
            "找一些不错的股票，价格不要太高，涨得还可以",
            "帮我选择一些有潜力的中小盘股票，最好是最近表现不错的",
        ],
        
        "⚠️ 特殊符号格式": [
            "股价>10元 && 涨幅>3% && 市值>50亿",
            "PE<30 & PB<2 & 涨幅>2%",
        ],
    }
    
    total_success = 0
    total_tests = 0
    
    for category, test_cases in test_categories.items():
        print(f"\n{category}")
        print("-" * 60)
        
        category_success = 0
        
        for test_case in test_cases:
            total_tests += 1
            result = parser.parse_rule(test_case)
            conditions_found = len(result['conditions'])
            
            if conditions_found > 0:
                total_success += 1
                category_success += 1
                status = "✅"
            else:
                status = "❌"
            
            print(f"{status} \"{test_case}\" -> {conditions_found}个条件")
        
        success_rate = category_success / len(test_cases) * 100
        print(f"分类成功率: {success_rate:.1f}%")
    
    overall_success_rate = total_success / total_tests * 100
    print(f"\n📊 总体分析")
    print(f"总成功率: {overall_success_rate:.1f}%")
    
    return overall_success_rate

def analyze_pattern_coverage():
    """分析正则表达式模式覆盖情况"""
    parser = AIRuleParser()
    
    print("\n🎯 正则表达式模式分析")
    print("-" * 60)
    
    pattern_categories = {
        "价格相关": ['price_above', 'price_below', 'price_range'],
        "涨跌幅相关": ['change_above', 'change_below'],
        "成交量相关": ['volume_above', 'volume_ratio'],
        "技术指标": ['ma_above', 'ma_below', 'rsi_above', 'rsi_below', 'rsi_range'],
        "市值相关": ['market_cap_above', 'market_cap_below'],
        "估值相关": ['pe_above', 'pe_below', 'pb_above', 'pb_below'],
        "趋势相关": ['consecutive_up', 'consecutive_down', 'breakthrough_high', 'breakthrough_low'],
    }
    
    for category, patterns in pattern_categories.items():
        print(f"\n{category}: {len(patterns)}个模式")
        for pattern in patterns:
            if pattern in parser.rule_patterns:
                regex = parser.rule_patterns[pattern]
                print(f"  ✅ {pattern}: {regex[:50]}...")
            else:
                print(f"  ❌ {pattern}: 未找到")

def provide_improvement_suggestions():
    """提供改进建议"""
    print("\n💡 改进建议")
    print("=" * 60)
    
    suggestions = [
        "1. 增强自然语言理解",
        "   - 添加更多同义词支持（如：超过/高于/大于）",
        "   - 支持更灵活的数字表达（如：一百亿/100亿）",
        "   - 处理否定词（如：不要太高/避免）",
        
        "2. 改进组合逻辑",
        "   - 支持OR逻辑（或者/或）",
        "   - 支持括号分组",
        "   - 处理复杂的逻辑关系",
        
        "3. 增加语义理解",
        "   - 理解模糊描述（如：不错的/有潜力的）",
        "   - 支持相对概念（如：中小盘/大盘股）",
        "   - 处理时间概念（如：近期/最近）",
        
        "4. 扩展领域知识",
        "   - 添加行业概念支持",
        "   - 支持概念板块筛选",
        "   - 理解股票术语",
        
        "5. 提升容错能力",
        "   - 处理拼写错误",
        "   - 支持多种表达方式",
        "   - 提供智能提示",
    ]
    
    for suggestion in suggestions:
        print(suggestion)

def demonstrate_current_strengths():
    """展示当前系统的优势"""
    print("\n🌟 当前系统优势")
    print("=" * 60)
    
    strengths = [
        "✅ 支持中文自然语言输入",
        "✅ 覆盖主要股票筛选指标",
        "✅ 正则表达式匹配准确",
        "✅ 支持数值范围条件",
        "✅ 多条件AND逻辑组合",
        "✅ 灵活的操作符支持",
        "✅ 单位自动转换（亿/万）",
        "✅ 技术指标集成",
        "✅ 异常处理机制",
        "✅ 可扩展的架构设计",
    ]
    
    for strength in strengths:
        print(strength)

if __name__ == "__main__":
    success_rate = analyze_nlp_capabilities()
    analyze_pattern_coverage()
    demonstrate_current_strengths()
    provide_improvement_suggestions()
    
    print("\n" + "=" * 80)
    print(f"📋 总结: 当前系统成功率为 {success_rate:.1f}%，在基础条件识别方面表现优秀")
    print("建议重点改进自然语言理解和复杂逻辑处理能力")
    print("=" * 80)