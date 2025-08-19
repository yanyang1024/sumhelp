#!/usr/bin/env python3
"""
创建示例图表用于演示
"""

import matplotlib.pyplot as plt
import numpy as np
import json

def create_sample_chart():
    """创建示例图表"""
    
    # 设置中文字体
    plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 创建数据
    categories = ['科技', '金融', '医疗', '消费', '能源', '制造']
    values_2023 = [120, 95, 85, 110, 75, 90]
    values_2024 = [140, 105, 95, 125, 85, 100]
    
    x = np.arange(len(categories))
    width = 0.35
    
    # 创建图表
    fig, ax = plt.subplots(figsize=(12, 8))
    
    # 绘制柱状图
    bars1 = ax.bar(x - width/2, values_2023, width, label='2023年', color='skyblue', alpha=0.8)
    bars2 = ax.bar(x + width/2, values_2024, width, label='2024年', color='lightcoral', alpha=0.8)
    
    # 添加标签和标题
    ax.set_xlabel('行业类别', fontsize=12)
    ax.set_ylabel('营收增长率 (%)', fontsize=12)
    ax.set_title('A股各行业营收增长率对比 (2023 vs 2024)', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.legend()
    
    # 添加数值标签
    def autolabel(bars):
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{height}%',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3),
                       textcoords="offset points",
                       ha='center', va='bottom', fontsize=10)
    
    autolabel(bars1)
    autolabel(bars2)
    
    # 添加网格
    ax.grid(True, alpha=0.3)
    
    # 调整布局
    plt.tight_layout()
    
    # 保存图表
    plt.savefig('example_data/sample_chart.png', dpi=300, bbox_inches='tight')
    print("✅ 示例图表已保存到: example_data/sample_chart.png")
    
    # 显示图表
    plt.show()

def create_metadata():
    """创建对应的元数据"""
    metadata = {
        "title": "A股各行业营收增长率分析",
        "description": "2023-2024年A股上市公司各行业营收增长率对比分析",
        "period": "2023-2024",
        "sample_size": 5000,
        "analysis_focus": ["营收增长率", "行业分布", "年度对比"],
        "data_source": "Wind数据库",
        "analysis_date": "2024-04-15",
        "chart_type": "柱状图对比",
        "key_insights": [
            "科技行业增长最快，达到140%",
            "所有行业均呈现正增长",
            "消费和科技行业表现突出"
        ]
    }
    
    with open('example_data/sample_metadata.json', 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)
    
    print("✅ 示例元数据已保存到: example_data/sample_metadata.json")

if __name__ == "__main__":
    print("🎨 创建示例图表和元数据...")
    create_sample_chart()
    create_metadata()
    print("🎉 示例数据创建完成！") 