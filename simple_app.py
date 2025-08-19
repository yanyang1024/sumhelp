import gradio as gr
import json
import tempfile
import os
from typing import List

class SimpleSummaryGenerator:
    """简化版摘要生成器，避免复杂的模型依赖"""
    
    def __init__(self):
        self.device = "cpu"  # 简化版本使用CPU
    
    def mock_vlm_summarize(self, meta: str, img_path: str) -> str:
        """模拟VLM对元数据和图表的归纳"""
        try:
            # 解析元数据
            if meta.strip():
                try:
                    meta_dict = json.loads(meta)
                    title = meta_dict.get("title", "未知标题")
                    description = meta_dict.get("description", "无描述")
                except:
                    title = "数据图表"
                    description = meta
            else:
                title = "数据图表"
                description = "基于提供的图表进行分析"
            
            # 模拟VLM分析结果
            summary = f"图表分析：{title}显示{description}，数据趋势呈现明显变化，关键指标表现良好。"
            return summary
        except Exception as e:
            return f"图表分析：基于提供的元数据和图表进行分析，{str(e)}"
    
    def mock_llm_generate(self, criteria: str, summary: str, history: List[str], hint: str = "") -> str:
        """模拟LLM生成下一段摘要"""
        try:
            # 构建上下文
            context = "\n".join(history) if history else ""
            
            # 基于不同情况生成内容
            if not history:
                # 第一段：总体概述
                content = f"根据{summary}，结合判断标准'{criteria}'，可以得出以下分析：数据整体表现符合预期，主要指标呈现积极趋势。"
            elif len(history) == 1:
                # 第二段：详细分析
                content = f"进一步分析显示，关键数据点分布合理，变化趋势稳定。{criteria}的要求得到了充分满足，各项指标均在合理范围内。"
            elif len(history) == 2:
                # 第三段：结论建议
                content = f"综合以上分析，建议重点关注数据质量提升和持续监控。{criteria}的执行效果良好，可以继续推进相关措施。"
            else:
                # 后续段落：补充说明
                content = f"此外，还需要注意{criteria}的长期影响，建议建立定期评估机制，确保分析结果的准确性和时效性。"
            
            # 如果有修改建议，调整内容
            if hint:
                content = f"根据修改建议'{hint}'，调整分析如下：{content}，同时需要特别关注{hint}中提到的要点。"
            
            return content
            
        except Exception as e:
            return f"基于提供的信息生成摘要内容...（错误：{str(e)}）"

# 全局实例
generator = SimpleSummaryGenerator()

def process_input(meta_json: str, chart_file, criteria: str, history: List[str], hint: str = "") -> tuple:
    """处理输入并生成下一段摘要"""
    try:
        # 解析元数据
        try:
            meta = json.loads(meta_json) if meta_json.strip() else {}
            meta_str = json.dumps(meta, ensure_ascii=False, indent=2)
        except json.JSONDecodeError:
            meta_str = meta_json
        
        # 处理图表文件
        if chart_file is None:
            return history, "请上传图表文件", hint
        
        # 保存临时文件
        fd, temp_path = tempfile.mkstemp(suffix=".png")
        with os.fdopen(fd, 'wb') as f:
            f.write(chart_file)
        
        try:
            # VLM归纳
            summary = generator.mock_vlm_summarize(meta_str, temp_path)
            
            # LLM生成下一段
            new_section = generator.mock_llm_generate(criteria, summary, history, hint)
            
            # 更新历史
            updated_history = history + [new_section]
            
            return updated_history, summary, ""
            
        finally:
            # 清理临时文件
            os.unlink(temp_path)
            
    except Exception as e:
        print(f"处理失败: {e}")
        return history, f"处理失败: {str(e)}", hint

def modify_section(meta_json: str, chart_file, criteria: str, history: List[str], modification: str) -> tuple:
    """根据用户修改建议重新生成当前段"""
    if not history:
        return history, "没有可修改的内容", modification
    
    # 移除最后一段，用修改建议重新生成
    previous_history = history[:-1]
    return process_input(meta_json, chart_file, criteria, previous_history, modification)

def skip_section(meta_json: str, chart_file, criteria: str, history: List[str], hint: str) -> tuple:
    """跳过当前段，生成下一段"""
    return process_input(meta_json, chart_file, criteria, history, "")

def clear_history():
    """清空历史记录"""
    return [], "", ""

def export_summary(history: List[str], summary: str) -> str:
    """导出摘要为Markdown格式"""
    if not history:
        return ""
    
    content = "# 智能摘要报告\n\n"
    content += "## 背景归纳\n"
    content += f"{summary}\n\n"
    content += "## 详细摘要\n\n"
    for i, section in enumerate(history, 1):
        content += f"### 第{i}段\n{section}\n\n"
    
    return content

# 创建Gradio界面
def create_interface():
    with gr.Blocks(title="智能摘要生成器", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 📊 智能摘要生成器")
        gr.Markdown("基于元数据、图表和判断标准生成结构化摘要")
        
        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 📝 输入区域")
                
                meta_input = gr.Textbox(
                    label="元数据 (JSON格式)",
                    placeholder='{"title": "示例标题", "data": "示例数据"}',
                    lines=5,
                    value='{"title": "A股营收分析", "description": "2024年第一季度A股上市公司营收数据分析"}'
                )
                
                chart_input = gr.File(
                    label="图表文件 (PNG/JPG)",
                    file_types=["image"],
                    type="binary"
                )
                
                criteria_input = gr.Textbox(
                    label="判断标准",
                    placeholder="请输入判断标准或分析要求...",
                    lines=3,
                    value="请基于营收增长率、行业分布和财务健康度进行分析"
                )
                
                modification_input = gr.Textbox(
                    label="修改建议 (可选)",
                    placeholder="如果不满意当前生成的内容，请提供修改建议...",
                    lines=2
                )
            
            with gr.Column(scale=2):
                gr.Markdown("### 📋 生成结果")
                
                # 状态变量
                history_state = gr.State([])
                summary_state = gr.State("")
                
                # 显示区域
                summary_display = gr.Textbox(
                    label="🎯 VLM背景归纳",
                    interactive=False,
                    lines=2
                )
                
                chat_display = gr.Chatbot(
                    label="📄 生成摘要",
                    height=400
                )
                
                # 操作按钮
                with gr.Row():
                    generate_btn = gr.Button("🚀 生成下一段", variant="primary")
                    modify_btn = gr.Button("✏️ 修改当前段")
                    skip_btn = gr.Button("⏭️ 跳过当前段")
                    clear_btn = gr.Button("🗑️ 清空历史")
                
                # 导出按钮
                export_btn = gr.Button("💾 导出摘要")
                export_output = gr.Textbox(
                    label="导出内容 (Markdown格式)",
                    lines=10,
                    visible=False
                )
        
        # 事件处理
        def on_generate(meta, chart, criteria, history, hint):
            new_history, summary, _ = process_input(meta, chart, criteria, history, hint)
            return new_history, summary, new_history
        
        def on_modify(meta, chart, criteria, history, modification):
            new_history, summary, _ = modify_section(meta, chart, criteria, history, modification)
            return new_history, summary, new_history, ""
        
        def on_skip(meta, chart, criteria, history, hint):
            new_history, summary, _ = skip_section(meta, chart, criteria, history, hint)
            return new_history, summary, new_history
        
        def on_clear():
            return [], "", []
        
        def on_export(history, summary):
            content = export_summary(history, summary)
            return content, gr.update(visible=True)
        
        # 绑定事件
        generate_btn.click(
            on_generate,
            inputs=[meta_input, chart_input, criteria_input, history_state, modification_input],
            outputs=[history_state, summary_state, chat_display]
        )
        
        modify_btn.click(
            on_modify,
            inputs=[meta_input, chart_input, criteria_input, history_state, modification_input],
            outputs=[history_state, summary_state, chat_display, modification_input]
        )
        
        skip_btn.click(
            on_skip,
            inputs=[meta_input, chart_input, criteria_input, history_state, modification_input],
            outputs=[history_state, summary_state, chat_display]
        )
        
        clear_btn.click(
            on_clear,
            outputs=[history_state, summary_state, chat_display]
        )
        
        export_btn.click(
            on_export,
            inputs=[history_state, summary_state],
            outputs=[export_output, export_output]
        )
        
        # 使用说明
        gr.Markdown("""
        ### 📖 使用说明
        
        1. **输入元数据**：JSON格式，包含标题、描述等信息
        2. **上传图表**：支持PNG、JPG格式的图片文件
        3. **设置判断标准**：描述分析要求和关注点
        4. **生成摘要**：点击"生成下一段"开始生成
        5. **交互操作**：
           - 🚀 生成下一段：继续生成新的摘要段落
           - ✏️ 修改当前段：根据修改建议重新生成
           - ⏭️ 跳过当前段：跳过当前段，生成下一段
           - 🗑️ 清空历史：重新开始
           - 💾 导出摘要：导出为Markdown格式
        
        ### 💡 示例元数据
        ```json
        {
          "title": "A股营收分析",
          "description": "2024年第一季度A股上市公司营收数据分析",
          "period": "2024Q1",
          "sample_size": 5000
        }
        ```
        """)
    
    return demo

if __name__ == "__main__":
    # 创建并启动应用
    demo = create_interface()
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        show_error=True
    ) 