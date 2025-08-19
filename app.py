import gradio as gr
import json
import tempfile
import os
from typing import List, Dict, Any
from transformers import pipeline, AutoTokenizer, AutoModelForCausalLM
from PIL import Image
import torch

class SummaryGenerator:
    def __init__(self):
        """初始化VLM和LLM模型"""
        self.vlm = None
        self.llm = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
    def load_models(self):
        """加载模型（延迟加载，避免启动时占用过多资源）"""
        if self.vlm is None:
            print("正在加载VLM模型...")
            try:
                # 使用Qwen-VL模型进行图文理解
                self.vlm = pipeline(
                    "image-text-to-text",
                    model="Qwen/Qwen-VL-Chat",
                    device_map="auto",
                    torch_dtype=torch.float16
                )
                print("VLM模型加载完成")
            except Exception as e:
                print(f"VLM模型加载失败: {e}")
                # 降级到文本模型
                self.vlm = None
        
        if self.llm is None:
            print("正在加载LLM模型...")
            try:
                # 使用ChatGLM3进行文本生成
                model_name = "THUDM/chatglm3-6b"
                self.tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_name,
                    trust_remote_code=True,
                    device_map="auto",
                    torch_dtype=torch.float16
                )
                print("LLM模型加载完成")
            except Exception as e:
                print(f"LLM模型加载失败: {e}")
                self.llm = None
    
    def vlm_summarize(self, meta: str, img_path: str) -> str:
        """使用VLM对元数据和图表进行归纳"""
        if self.vlm is None:
            return "图表分析：基于提供的元数据和图表进行分析"
        
        try:
            prompt = f"""请根据以下元数据与图表，用一句话总结关键发现和趋势：

元数据信息：
{meta}

请分析图表内容并给出简洁的归纳总结。"""
            
            result = self.vlm({"image": img_path, "text": prompt})
            return result[0]["generated_text"]
        except Exception as e:
            print(f"VLM处理失败: {e}")
            return "图表分析：基于提供的元数据和图表进行分析"
    
    def llm_generate_section(self, criteria: str, summary: str, history: List[str], hint: str = "") -> str:
        """使用LLM生成下一段摘要"""
        if self.model is None:
            return "基于提供的信息生成摘要内容..."
        
        try:
            # 构建上下文
            context = "\n".join(history) if history else ""
            
            prompt = f"""背景归纳：{summary}

判断标准：{criteria}

已采纳段落：
{context}

{hint if hint else "请继续写50-80字的总结，不要重复上文内容。"}"""
            
            # 生成回复
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=128,
                    do_sample=True,
                    temperature=0.7,
                    top_p=0.9,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            # 提取新生成的内容
            new_content = response[len(prompt):].strip()
            
            return new_content if new_content else "基于提供的信息生成摘要内容..."
            
        except Exception as e:
            print(f"LLM生成失败: {e}")
            return "基于提供的信息生成摘要内容..."

# 全局实例
generator = SummaryGenerator()

def process_input(meta_json: str, chart_file, criteria: str, history: List[str], hint: str = "") -> tuple:
    """处理输入并生成下一段摘要"""
    try:
        # 确保模型已加载
        generator.load_models()
        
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
            summary = generator.vlm_summarize(meta_str, temp_path)
            
            # LLM生成下一段
            new_section = generator.llm_generate_section(criteria, summary, history, hint)
            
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
                    value='{"title": "示例分析", "description": "这是一个示例分析"}'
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
                    value="请基于数据趋势和关键指标进行分析"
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
                
                # 下载按钮
                download_btn = gr.DownloadButton(
                    label="💾 下载摘要",
                    value="",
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
        
        def on_history_change(history):
            # 当历史记录更新时，生成下载内容
            if history:
                content = "# 智能摘要报告\n\n"
                content += "## 背景归纳\n"
                content += f"{summary_state.value}\n\n"
                content += "## 详细摘要\n\n"
                for i, section in enumerate(history, 1):
                    content += f"### 第{i}段\n{section}\n\n"
                return content
            return ""
        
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
        
        # 监听历史变化，更新下载内容
        history_state.change(
            on_history_change,
            inputs=[history_state],
            outputs=[download_btn]
        )
        
        # 键盘快捷键说明
        gr.Markdown("""
        ### ⌨️ 快捷键说明
        - **Enter**: 采纳当前段并生成下一段
        - **Ctrl+Z**: 撤销上一段
        - **Ctrl+S**: 保存当前摘要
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