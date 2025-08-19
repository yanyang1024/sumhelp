# 智能摘要生成器

基于大模型的智能摘要生成系统，支持元数据、图表和判断标准的三元组输入，提供交互式分段摘要生成功能。

## 功能特点

- 🎯 **VLM图文理解**：使用视觉语言模型分析图表和元数据
- 📝 **LLM文本生成**：基于ChatGLM3生成结构化摘要
- 🔄 **交互式编辑**：支持采纳、修改、跳过操作
- 📊 **分段生成**：流式输出，用户可实时控制
- 💾 **导出功能**：支持Markdown格式导出

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 运行应用

#### 简化版本（推荐）
```bash
python simple_app.py
```

#### 完整版本（需要GPU）
```bash
python app.py
```

### 3. 访问界面

打开浏览器访问：`http://localhost:7860`

## 使用流程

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

## 示例数据

项目包含示例数据文件：

- `example_data/sample_metadata.json`：示例元数据
- `example_data/sample_criteria.txt`：示例判断标准

## 技术架构

### 简化版本
- **前端**：Gradio界面
- **后端**：Python模拟逻辑
- **特点**：轻量级，无需GPU，快速部署

### 完整版本
- **VLM模型**：Qwen-VL-Chat（图文理解）
- **LLM模型**：ChatGLM3-6B（文本生成）
- **前端**：Gradio界面
- **特点**：功能完整，需要GPU支持

## 配置说明

### 模型配置
- VLM模型：`Qwen/Qwen-VL-Chat`
- LLM模型：`THUDM/chatglm3-6b`
- 设备：自动检测CUDA/CPU

### 生成参数
- 最大新token数：128
- 温度：0.7
- Top-p：0.9

## 部署建议

### 开发环境
```bash
# 安装依赖
pip install -r requirements.txt

# 运行简化版本
python simple_app.py
```

### 生产环境
```bash
# 使用GPU（推荐）
python app.py

# 或使用Docker
docker build -t summary-generator .
docker run -p 7860:7860 summary-generator
```

## 扩展功能

### 已实现
- ✅ 基础摘要生成
- ✅ 交互式编辑
- ✅ 分段输出
- ✅ 导出功能

### 待实现
- 🔄 流式输出优化
- 🔄 会话持久化
- 🔄 多用户支持
- 🔄 API接口

## 注意事项

1. **GPU要求**：完整版本需要CUDA支持的GPU
2. **内存要求**：建议16GB以上内存
3. **模型下载**：首次运行会自动下载模型文件
4. **文件格式**：图表支持PNG、JPG格式

## 故障排除

### 常见问题

1. **模型加载失败**
   - 检查网络连接
   - 确认GPU驱动正确安装
   - 尝试使用简化版本

2. **内存不足**
   - 使用简化版本
   - 减少batch size
   - 使用模型量化版本

3. **端口占用**
   - 修改`server_port`参数
   - 检查端口使用情况

## 贡献指南

欢迎提交Issue和Pull Request！

## 许可证

MIT License 