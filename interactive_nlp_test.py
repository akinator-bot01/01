#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交互式自然语言测试工具
允许用户输入自然语言条件并实时查看解析结果
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from stock_analyzer import AIRuleParser

def interactive_test():
    """交互式测试自然语言解析"""
    parser = AIRuleParser()
    
    print("=" * 80)
    print("🤖 智能股票筛选 - 自然语言测试工具")
    print("=" * 80)
    print("\n📝 使用说明:")
    print("• 输入自然语言描述的股票筛选条件")
    print("• 系统会解析并显示识别到的条件")
    print("• 输入 'quit' 或 'exit' 退出")
    print("• 输入 'examples' 查看示例")
    
    examples = [
        "股价大于10元",
        "涨幅大于3%且市值大于50亿",
        "PE小于30且PB小于2",
        "股价在15到50元之间",
        "成交量大于100万手",
        "RSI大于70",
        "连续3天上涨",
        "突破新高",
        "市值大于100亿且PE小于20且涨幅大于2%",
        "股价>10元 && 涨幅>3% && 市值>50亿",
    ]
    
    while True:
        print("\n" + "-" * 60)
        user_input = input("🔍 请输入筛选条件: ").strip()
        
        if user_input.lower() in ['quit', 'exit', '退出', 'q']:
            print("👋 感谢使用！")
            break
        
        if user_input.lower() in ['examples', 'example', '示例', 'help']:
            print("\n📚 示例条件:")
            for i, example in enumerate(examples, 1):
                print(f"  {i:2d}. {example}")
            continue
        
        if not user_input:
            print("⚠️  请输入有效的筛选条件")
            continue
        
        print(f"\n🔄 正在解析: \"{user_input}\"")
        
        try:
            result = parser.parse_rule(user_input)
            conditions = result['conditions']
            logic = result['logic']
            
            if not conditions:
                print("❌ 未识别到任何有效条件")
                print("💡 提示: 尝试使用更明确的表达，如 '股价大于10元'")
            else:
                print(f"✅ 成功识别到 {len(conditions)} 个条件")
                print(f"🔗 逻辑关系: {logic}")
                print("\n📊 识别到的条件:")
                
                for i, condition in enumerate(conditions, 1):
                    field_name = get_field_display_name(condition['field'])
                    operator_name = get_operator_display_name(condition['operator'])
                    value = condition['value']
                    
                    print(f"   {i}. {field_name} {operator_name} {value}")
                
                # 显示可能的SQL查询（示例）
                print("\n🔍 等效查询条件:")
                sql_parts = []
                for condition in conditions:
                    field = condition['field']
                    op = condition['operator']
                    value = condition['value']
                    sql_parts.append(f"{field} {op} {value}")
                
                sql_query = f" {logic} ".join(sql_parts)
                print(f"   {sql_query}")
                
        except Exception as e:
            print(f"❌ 解析出错: {str(e)}")
            print("💡 请检查输入格式是否正确")

def get_field_display_name(field):
    """获取字段的显示名称"""
    field_names = {
        'current_price': '股价',
        'change_pct': '涨跌幅',
        'volume': '成交量',
        'market_cap': '市值',
        'pe_ratio': '市盈率',
        'pb_ratio': '市净率',
        'ma5': '5日均线',
        'ma10': '10日均线',
        'ma20': '20日均线',
        'ma60': '60日均线',
        'rsi': 'RSI指标',
        'consecutive_days': '连续天数',
        'breakthrough': '突破'
    }
    return field_names.get(field, field)

def get_operator_display_name(operator):
    """获取操作符的显示名称"""
    operator_names = {
        '>': '大于',
        '<': '小于',
        '>=': '大于等于',
        '<=': '小于等于',
        '=': '等于',
        '!=': '不等于',
        'between': '介于',
        'in': '包含在',
        'not_in': '不包含在'
    }
    return operator_names.get(operator, operator)

def show_system_capabilities():
    """显示系统能力概览"""
    print("\n🎯 系统能力概览")
    print("=" * 60)
    
    capabilities = {
        "✅ 支持的指标": [
            "股价 (价格区间、大于、小于)",
            "涨跌幅 (百分比)",
            "成交量 (万手、亿元)",
            "市值 (亿元)",
            "市盈率 PE",
            "市净率 PB",
            "技术指标 (均线、RSI)",
            "趋势 (连续涨跌、突破)"
        ],
        
        "✅ 支持的表达方式": [
            "中文自然语言",
            "数学符号 (>, <, >=, <=)",
            "逻辑连接词 (且、和、并且)",
            "单位自动识别 (元、%、亿、万)",
            "范围表达 (在...之间)"
        ],
        
        "⚠️ 当前限制": [
            "不支持OR逻辑 (或者)",
            "不支持括号分组",
            "不理解模糊描述",
            "不支持行业概念",
            "不处理否定表达"
        ]
    }
    
    for category, items in capabilities.items():
        print(f"\n{category}:")
        for item in items:
            print(f"  • {item}")

if __name__ == "__main__":
    show_system_capabilities()
    interactive_test()