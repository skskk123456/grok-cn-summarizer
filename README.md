# Grok CN Summarizer

一个刚起步的个人小项目：用 Grok API 把中文长文整理成简短摘要和要点列表。

这是我学习用 Grok 构建应用的第一个公开项目，目前处于早期阶段。目标是先做一个简单、能跑通的命令行工具，再根据实际使用反馈慢慢完善。

## 功能

- 读取一段中文文本（文件或标准输入）
- 调用 Grok API 生成一句话摘要
- 输出 3–5 条关键要点
- 模型可通过环境变量配置

## 使用

需要先在 xAI 控制台创建 API key，并设置为环境变量（不要把 key 写进代码或提交到仓库）：

```bash
export XAI_API_KEY="your-api-key"
# 可选：指定模型，默认 grok-4.7
export XAI_MODEL="grok-4.7"

python3 summarizer.py article.txt
# 或
cat article.txt | python3 summarizer.py
```

## 说明

- 只使用 Python 标准库，无需安装第三方依赖。
- API endpoint: `https://api.x.ai/v1/chat/completions`

## 后续计划

- 支持直接输入网页链接
- 支持输出 Markdown 格式
- 增加简单的测试
