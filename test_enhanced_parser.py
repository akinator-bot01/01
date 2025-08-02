#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试增强版自然语言解析器
验证复杂描述、口语化表达、OR逻辑等功能
"""

from enhanced_nlp_parser import EnhancedNLPParser
import json

def test_enhanced_parser():
    """测试增强版解析器的各种功能"""
    parser = EnhancedNLPParser()
    
    print("🚀 增强版自然语言解析器测试")
    print("=" * 50)
    
    # 测试用例
    test_cases = [
        # 1. 复杂自然语言描述
        "寻找市值超过200亿元的大盘股，要求市盈率低于25倍",
        "筛选出股价在10到50元之间，成交量活跃的中小盘股票",
        "找出新能源板块中涨幅大于5%且市值超过100亿的股票",
        
        # 2. 口语化表达
        "找一些不错的股票，价格不要太高",
        "帮我选几只有潜力的成长股",
        "推荐一些表现不错的科技股",
        
        # 3. OR逻辑测试
        "股价大于20元或者涨幅超过5%",
        "市值超过100亿或PE小于15倍",
        "新能源概念或者科技股",
        
        # 4. 模糊概念处理
        "寻找有潜力的股票",
        "表现不错的大盘股",
        "比较活跃的股票",
        
        # 5. 行业和概念板块
        "新能源汽车概念股",
        "人工智能板块的股票",
        "医药生物行业龙头股",
        
        # 6. 否定表达
        "不是ST股票，价格不超过30元",
        "排除亏损股，选择盈利能力强的",
        
        # 7. 复合条件
        "(股价大于10元且小于30元) 或者 (涨幅大于3%且成交量活跃)",
        "市值100亿以上的大盘股，同时PE小于20且PB小于2",
        
        # 8. 时间和趋势概念
        "最近表现强势的股票",
        "连续上涨的股票",
        "突破前期高点的股票"
    ]
    
    success_count = 0
    total_count = len(test_cases)
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 测试 {i}: {test_case}")
        print("-" * 40)
        
        try:
            result = parser.parse_rule(test_case)
            
            print(f"✅ 解析成功")
            print(f"   条件数量: {len(result['conditions'])}")
            print(f"   逻辑关系: {result['logic']}")
            print(f"   置信度: {result['confidence']:.2f}")
            
            if result['conditions']:
                print("   识别的条件:")
                for j, condition in enumerate(result['conditions'], 1):
                    print(f"     {j}. {condition.get('description', '未知条件')}")
            
            if result['confidence'] >= 0.6:
                success_count += 1
                print("   🎯 解析质量: 良好")
            else:
                print("   ⚠️ 解析质量: 需要改进")
                
        except Exception as e:
            print(f"❌ 解析失败: {str(e)}")
    
    print("\n" + "=" * 50)
    print(f"📊 测试总结:")
    print(f"   总测试数: {total_count}")
    print(f"   成功解析: {success_count}")
    print(f"   成功率: {success_count/total_count*100:.1f}%")
    
    # 功能特性测试
    print("\n🔍 功能特性测试:")
    print("-" * 30)
    
    # 测试OR逻辑支持
    or_test = "股价大于20元或者涨幅超过5%"
    or_result = parser.parse_rule(or_test)
    print(f"OR逻辑支持: {'✅' if or_result['logic'] == 'OR' else '❌'}")
    
    # 测试模糊概念处理
    fuzzy_test = "寻找有潜力的股票"
    fuzzy_result = parser.parse_rule(fuzzy_test)
    print(f"模糊概念处理: {'✅' if len(fuzzy_result['conditions']) > 0 else '❌'}")
    
    # 测试行业概念支持
    industry_test = "新能源汽车概念股"
    industry_result = parser.parse_rule(industry_test)
    print(f"行业概念支持: {'✅' if len(industry_result['conditions']) > 0 else '❌'}")
    
    # 测试否定表达
    negation_test = "不是ST股票，价格不超过30元"
    negation_result = parser.parse_rule(negation_test)
    print(f"否定表达支持: {'✅' if len(negation_result['conditions']) > 0 else '❌'}")
    
    print("\n🎉 测试完成！")
    
    return success_count, total_count

def interactive_test():
    """交互式测试"""
    parser = EnhancedNLPParser()
    
    print("\n🤖 增强版解析器交互测试")
    print("输入自然语言描述，查看解析结果")
    print("输入 'quit' 退出")
    print("-" * 40)
    
    while True:
        try:
            user_input = input("\n请输入筛选条件: ").strip()
            
            if user_input.lower() == 'quit':
                print("👋 再见！")
                break
            
            if not user_input:
                continue
            
            result = parser.parse_rule(user_input)
            
            print(f"\n📋 解析结果:")
            print(f"   原始输入: {user_input}")
            print(f"   条件数量: {len(result['conditions'])}")
            print(f"   逻辑关系: {result['logic']}")
            print(f"   置信度: {result['confidence']:.2f}")
            
            if result['conditions']:
                print("   识别的条件:")
                for i, condition in enumerate(result['conditions'], 1):
                    desc = condition.get('description', '未知条件')
                    print(f"     {i}. {desc}")
            else:
                print("   ⚠️ 未识别到有效条件")
            
            # 显示改进建议
            if result['confidence'] < 0.7:
                print("\n💡 改进建议:")
                print("   - 尝试使用更具体的数值条件")
                print("   - 使用标准的股票术语")
                print("   - 避免过于模糊的描述")
                
        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 解析错误: {str(e)}")

if __name__ == "__main__":
    # 运行批量测试
    success, total = test_enhanced_parser()
    
    # 询问是否进行交互测试
    if input(f"\n是否进行交互测试？(y/n): ").lower().startswith('y'):
        interactive_test()