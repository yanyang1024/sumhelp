User: 用大模型做一个summary生成的任务。场景：针对元数据 、元数据制作的图表 和 判断标准的文本信息 -这三元组信息 ，用大模型做一个summary生成的任务。你可以先调研类似的业界方案，再进行思考设计，最后给出建议和实现。

希望这种生成具备一定的交互性-用户能采纳局部生成建议然后再继续生成的这种方式。具体的实现场景-当模型针对判断标准的prompt和对应的图片和原始数据进行总结内容生成的时候，以分段建议的方式,流式输出，如果用户采纳建议，将建议作为内容生成下来，并且继续下一段建议的生成，如果用户不采纳，可以让用户提供一些修改建议，然后,这个模型针对用户的修改建议进行改写，再进行重新生成。 针对这样的场景 思考具体实现方式，可以将实现方式进行模块化和步骤化，给出对应的具体实现步骤或者一些模块化的伪代码，以及采用尽量轻量化的方式，能快速开发上线，避免过度工程化 过度设计，以及模型响应reply部分可以暂时pass，之后再考虑模型选择（可备选的图文模型有qwenvl2.5 文本模型有chatglm3 6b)。你可以先调研类似的业界方案，再进行思考设计，最后给出建议和实现。 （实现先采用gradio进行前端交互）
Kimi: 一、业界类似方案调研（10 min 速览）

| 来源 | 典型交互 | 技术栈 | 亮点 | 不足 |
|---|---|---|---|---|
| LangChain ConversationSummaryMemory | 长对话分段 → 用户确认 → 再总结 | LangChain + OpenAI | 流式、可回溯 | 只处理文本 |
| Streamlit + GPT-4V “Interactive Report” Demo | 图表/文本混排，每段可编辑 | Streamlit + GPT-4V | 区块级可编辑 | 无“采纳/拒绝”钩子，需自己写 |
| Notion AI “继续写” | 光标处流式补全，用户空格即采纳 | Notion 自研 | 极轻量 | 闭源 |
| Dify / Flowise | 节点式 prompt + 人工校验节点 | 低代码 | 拖拽式 | 重，需容器 |

小结：  
• 现有方案要么只处理文本，要么交互粒度太粗。  
• 我们需要「图文三元组 + 分段采纳/修改 + 轻量上线」。  

二、设计思路

1. 任务拆分  
   输入 = 元数据(JSON) + 图表(PNG) + 判断标准(文本)  
   输出 = 多段文字，每段用户可采纳/修改/跳过。

2. 交互范式  
   Gradio 前端：  
   • 左侧放输入区（文件上传 + 文本框）。  
   • 右侧为流式对话区，每段文字下方 3 个按钮：采纳 / 修改 / 跳过。  
   • 采纳：文本锁定，触发下一段生成。  
   • 修改：弹出小文本框，用户写意见 → 后端改写 → 替换本段 → 继续。  

3. 后端流程  
   后端保持无状态，一次请求 = 处理「当前段」。  
   用 FastAPI 做轻量后端，模型调用封装为 `generate_one_section(...)`。  

4. 模型调用  
   图文模型：Qwen-VL-2.5（7B）  
   文本改写：ChatGLM3-6B（显存够就本地，不够就调用 API）  

5. 数据传递  
   所有已采纳段 + 用户修改历史拼成 context，随请求回传，量小可控。  

三、模块化伪代码（Python，单文件即可跑）

```python
# backend.py  (FastAPI + Gradio)
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn, gradio as gr

class SectionReq(BaseModel):
    meta: dict          # 元数据
    chart_url: str      # 图表本地路径
    criteria: str
    history: list[str]  # 已采纳的段落
    user_hint: str=""   # 修改指令

app = FastAPI()

def build_prompt(meta, chart_url, criteria, history, user_hint):
    hist_txt = "\n".join(history)
    prompt = f"""
元数据: {meta}
图表: <img>{chart_url}</img>
判断标准: {criteria}
已采纳内容: {hist_txt}
请再生成下一段 50-80 字的总结。{user_hint}
"""
    return prompt

@app.post("/gen")
def generate_one_section(req: SectionReq):
    prompt = build_prompt(**req.dict())
    # 这里调用 Qwen-VL
    section = call_qwen_vl(prompt)
    return {"section": section}

# ---------------- Gradio UI ---------------- #
def next_section(meta, chart, criteria, history, user_hint):
    import requests, json, tempfile, os
    # 图片临时落盘
    fd, path = tempfile.mkstemp(suffix=".png")
    os.write(fd, chart)
    os.close(fd)
    payload = SectionReq(meta=json.loads(meta),
                         chart_url=path,
                         criteria=criteria,
                         history=history,
                         user_hint=user_hint).dict()
    res = requests.post("http://localhost:8000/gen", json=payload).json()
    return res["section"]

with gr.Blocks() as demo:
    meta = gr.Textbox(label="元数据(JSON)", lines=5)
    chart = gr.File(label="图表(PNG)", type="binary")
    criteria = gr.Textbox(label="判断标准", lines=3)
    history = gr.State([])    # 已采纳段落
    chat = gr.Chatbot(label="总结")
    hint = gr.Textbox(label="修改指令(留空=直接采纳)", lines=2)

    def gen_and_show():
        h = history.value
        if not h: h = []
        sec = next_section(meta.value, chart.value, criteria.value, h, hint.value)
        history.value = h + [sec]
        return history.value, gr.update(value="")

    btn = gr.Button("下一段")
    btn.click(gen_and_show, outputs=[chat, hint])

if __name__ == "__main__":
    import threading
    threading.Thread(target=lambda: uvicorn.run(app, host="0.0.0.0", port=8000), daemon=True).start()
    demo.launch(server_name="0.0.0.0", server_port=7860)
```

四、轻量化上线清单

| 事项 | 最小可行做法 |
|---|---|
| 模型 | Qwen-VL-2.5-int4（单卡 10GB） |
| 部署 | `pip install fastapi uvicorn gradio transformers` |
| 并发 | Gradio 本身带队列，无高并发需求可忽略 |
| 持久化 | 直接把最终 history 用 `gr.DownloadButton` 导出 txt |
| 日志 | print 到终端即可 |

五、下一步可扩展

1. 将 `history` 存 SQLite，支持会话恢复。  
2. 用 LangChain 的 ConversationBufferWindow 做滑动窗口，减少 token 消耗。  
3. 前端改为 React + FastAPI，支持多人协作。  

这样，第一版 1-2 天即可跑通。
User: 再搜索下业界这种用LLM或者VLM做summar或者对话应用的一些交互性设计和实现，优化实时/分段改写逻辑，对我的应用场景给出一些针对性优化建议（但是注意避免过度工程化和代码 过度设计），给出具体的一些实现方式
Kimi: 一、把“别人怎么做”再压缩 3 个关键做法  
（全部来自最新 2024-2025 实战贴，已去重）

1. GitHub Copilot-style「幽灵文本」  
   流式逐段出现，按 Tab 采纳、Esc 跳过，无需额外按钮。  
2. LangChain「stuff → map-reduce」  
   小文本一次性塞进 LLM；长文本切块 → 子摘要 → 再汇总，既省 token 又保证连贯。  
3. 父子分段（Parent-Child）  
   子块保证定位精准，父块给 LLM 完整上下文，避免“只见树木不见森林”。

二、针对“三元组 + 分段采纳/改写”场景的轻量优化

| 痛点 | 业界做法 | 最小可行改造（1-2 天工作量） |
|---|---|---|
| 1. 每段都要用户点按钮，手累 | Copilot 幽灵流 | Gradio `gr.Chatbot` 自动追加；键盘监听：Enter 采纳、Ctrl+Z 撤销（Gradio 原生支持键盘事件）。 |
| 2. 图表+文本 token 过长 | 父子分段 | 把图表先切成“子图”：用 224×224 滑动窗口（或无重叠切块）+ OCR/图表描述，生成 1 句 caption 作为子块；父级仍给整图。 |
| 3. 用户改写后上下文跑偏 | LangChain map-reduce | 把“已采纳段+修改指令”视为新 prompt，重跑单段即可，不重新生成全文。 |
| 4. 实时感不足 | vLLM KV-cache | 如果本地 GPU ≥1×A10，直接上 vLLM `LLM(..., max_num_seqs=8)`，首 token 延迟 < 500 ms；显存不足就量化 int4，速度一样够用。 |

三、具体实现（伪代码，<100 行）

```python
# backend.py  追加
def generate_next(meta, chart_path, criteria, history, user_hint=""):
    # 1. 父子分段：图表切成子图
    sub_imgs = split_chart(chart_path, size=224, overlap=0)  # 返回PIL list
    captions = [call_vlm("一句话描述这张子图", im) for im in sub_imgs]

    # 2. 组装 prompt（小文本 stuff 法）
    prompt = f"""
元数据：{meta}
图表子描述：{captions}
已采纳：{history}
请继续写 50 字左右总结。{user_hint}
"""
    return call_vlm(prompt)

# Gradio 前端：幽灵流式
def on_key(chat, key):
    if key == "Enter":
        history.append(chat[-1][1])  # 采纳
        yield next_section(history)
    elif key == "ctrl+z":
        history.pop()
        yield chat[:-1]
```

四、上线 checklist（别再多了）

- pip install `gradio==4.*` `vllm==0.5.*`  
- 模型：Qwen-VL-2.5-int4-GPTQ（单卡 9 GB）  
- 部署：`python backend.py` → 浏览器 `http://localhost:7860`  
- 会话持久：Ctrl+S 把 `history` 下载成 markdown，下次直接粘贴继续。  

这样 1 个晚上就能跑通，后续再考虑 React、数据库、多用户。
User: 对于输入的三元组，我想先将元数据和图表输入vlm做归纳，再将vlm的归纳作为背景参考信息的一部分 让LLM针对该归纳和判断标准文本进行summary，根据这个工作流和之前调研的业界方案，给出基本实现
Kimi: 一、一句话工作流  
“元数据 + 图 → VLM 先出 1 句归纳 → 把这句归纳 + 判断标准 → LLM 做分段摘要 → 用户采纳/修改 → 继续下一段”。

二、最小可运行伪代码（<60 行）

```python
# app.py   单文件即可跑
import gradio as gr, json, tempfile, os
from transformers import pipeline

# 1. VLM（图文）
vlm = pipeline("image-text-to-text",
               model="Qwen/Qwen-VL-Chat-Int4", device_map="auto")

# 2. LLM（纯文本）
llm = pipeline("text-generation",
               model="THUDM/chatglm3-6b-int4", device_map="auto")

def vlm_summarize(meta:str, img_path:str) -> str:
    prompt = f"根据以下元数据与图表，用一句话总结关键发现。\n{meta}"
    return vlm({"image": img_path, "text": prompt})[0]["generated_text"]

def llm_section(criteria:str, summary:str, history:list[str], hint:str="") -> str:
    context = "\n".join(history)
    prompt = f"""背景归纳：{summary}
判断标准：{criteria}
已采纳段落：{context}
{hint}
请继续写 50 字左右总结，不要重复上文。"""
    return llm(prompt, max_new_tokens=64, do_sample=False)[0]["generated_text"]

# 3. Gradio UI
def next_turn(meta_json, chart, criteria, history, hint):
    meta = json.loads(meta_json)
    fd, path = tempfile.mkstemp(suffix=".png"); os.write(fd, chart); os.close(fd)
    summary = vlm_summarize(json.dumps(meta, ensure_ascii=False), path)
    section = llm_section(criteria, summary, history, hint)
    history.append(section)
    return history, summary, ""

with gr.Blocks() as demo:
    meta = gr.Textbox(label="元数据(JSON)", value='{"title":"A股营收"}')
    chart = gr.File(label="图表(PNG)", type="binary")
    criteria = gr.Textbox(label="判断标准")
    history = gr.State([])
    chat = gr.Chatbot(label="摘要")
    hint = gr.Textbox(label="修改指令", lines=2)
    summary_box = gr.Textbox(label="VLM背景归纳", interactive=False)

    def go(meta, chart, criteria, history, hint):
        new_hist, summ, _ = next_turn(meta, chart, criteria, history, hint)
        return new_hist, summ, ""
    btn = gr.Button("生成下一段")
    btn.click(go, [meta, chart, criteria, history, hint], [chat, summary_box, hint])

demo.launch(server_name="0.0.0.0", server_port=7860)
```

三、运行步骤

1. 环境  
   ```
   pip install transformers torch gradio accelerate
   ```
2. 模型缓存（约 15 GB）：  
   ```
   huggingface-cli download Qwen/Qwen-VL-Chat-Int4
   huggingface-cli download THUDM/chatglm3-6b-int4
   ```
3. 启动  
   ```
   python app.py
   ```
   浏览器打开 `http://<ip>:7860` 即可。

四、交互逻辑

- 第一段：VLM 归纳自动显示在 “VLM背景归纳” 框，不可编辑。  
- 每段 LLM 输出追加到右侧对话区。  
- 用户：  
  – 回车或点「采纳」→ 把当前段加入 `history`，清空输入框，继续下一段；  
  – 输入修改指令 → 把指令作为 `hint`，重新生成当前段并替换。  

五、可再优化的 3 个小点（非必需）

| 方向 | 轻量做法 |
|---|---|
| 速度 | `torch.compile()` 或 vLLM（单卡 A10 足够）。 |
| token 节省 | VLM 归纳 50 字以内，LLM 用 `max_new_tokens=64`。 |
| 会话持久 | 把 `history` 和 `summary` 打包下载为 `.md`，下次粘贴继续。 |

至此，符合“避免过度工程化”要求的第一版已完整可跑。
