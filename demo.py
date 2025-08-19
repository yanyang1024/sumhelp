#!/usr/bin/env python3
"""
智能摘要生成器演示脚本
展示如何使用系统进行摘要生成
"""

import json
import os
from simple_app import SimpleSummaryGenerator, process_input

def demo_summary_generation():
    """演示摘要生成流程"""
    
    print("🚀 智能摘要生成器演示")
    print("=" * 50)
    
    # 初始化生成器
    generator = SimpleSummaryGenerator()
    
    # 加载示例数据
    print("📊 加载示例数据...")
    
    # 读取元数据
    with open('example_data/sample_metadata.json', 'r', encoding='utf-8') as f:
        metadata = json.load(f)
    
    # 读取判断标准
    with open('example_data/sample_criteria.txt', 'r', encoding='utf-8') as f:
        criteria = f.read()
    
    # 读取图表文件
    with open('example_data/sample_chart.png', 'rb') as f:
        chart_file = f.read()
    
    print(f"✅ 元数据: {metadata['title']}")
    print(f"✅ 判断标准: {criteria[:50]}...")
    print(f"✅ 图表文件: {len(chart_file)} bytes")
    
    print("\n" + "=" * 50)
    print("🎯 开始生成摘要...")
    print("=" * 50)
    
    # 模拟完整的摘要生成流程
    history = []
    meta_json = json.dumps(metadata, ensure_ascii=False)
    
    # 第一段：总体概述
    print("\n📝 生成第1段：总体概述")
    history, summary, _ = process_input(meta_json, chart_file, criteria, history, "")
    print(f"VLM归纳: {summary}")
    print(f"生成内容: {history[-1]}")
    
    # 第二段：详细分析
    print("\n📝 生成第2段：详细分析")
    history, summary, _ = process_input(meta_json, chart_file, criteria, history, "")
    print(f"生成内容: {history[-1]}")
    
    # 第三段：结论建议
    print("\n📝 生成第3段：结论建议")
    history, summary, _ = process_input(meta_json, chart_file, criteria, history, "")
    print(f"生成内容: {history[-1]}")
    
    # 演示修改功能
    print("\n" + "=" * 50)
    print("✏️ 演示修改功能...")
    print("=" * 50)
    
    modification = "请更详细地分析科技行业的增长原因"
    print(f"修改建议: {modification}")
    
    from simple_app import modify_section
    new_history, summary, _ = modify_section(meta_json, chart_file, criteria, history, modification)
    print(f"修改后内容: {new_history[-1]}")
    
    # 导出最终摘要
    print("\n" + "=" * 50)
    print("💾 导出最终摘要...")
    print("=" * 50)
    
    from simple_app import export_summary
    final_content = export_summary(new_history, summary)
    
    # 保存到文件
    with open('example_data/generated_summary.md', 'w', encoding='utf-8') as f:
        f.write(final_content)
    
    print("✅ 摘要已保存到: example_data/generated_summary.md")
    print("\n📄 生成的摘要内容:")
    print("-" * 30)
    print(final_content)

def demo_interactive_features():
    """演示交互功能"""
    
    print("\n" + "=" * 50)
    print("🔄 交互功能演示")
    print("=" * 50)
    
    print("""
交互功能包括：

1. 🚀 生成下一段
   - 点击按钮生成新的摘要段落
   - 支持连续生成多段内容

2. ✏️ 修改当前段
   - 提供修改建议
   - 系统根据建议重新生成

3. ⏭️ 跳过当前段
   - 跳过不满意的段落
   - 直接生成下一段

4. 🗑️ 清空历史
   - 重新开始生成过程

5. 💾 导出摘要
   - 导出为Markdown格式
   - 包含完整的摘要报告
    """)

def main():
    """主演示函数"""
    
    print("🎉 欢迎使用智能摘要生成器！")
    print("本演示将展示如何使用系统进行摘要生成")
    
    try:
        # 运行摘要生成演示
        demo_summary_generation()
        
        # 运行交互功能演示
        demo_interactive_features()
        
        print("\n" + "=" * 50)
        print("🎯 演示完成！")
        print("=" * 50)
        print("""
下一步操作：

1. 启动Web界面：
   python simple_app.py

2. 访问界面：
   http://localhost:7860

3. 使用示例数据：
   - 元数据: example_data/sample_metadata.json
   - 图表: example_data/sample_chart.png
   - 判断标准: example_data/sample_criteria.txt

4. 查看生成的摘要：
   example_data/generated_summary.md
        """)
        
    except Exception as e:
        print(f"❌ 演示过程中出现错误: {e}")
        print("请检查示例数据文件是否存在")

if __name__ == "__main__":
    main() 