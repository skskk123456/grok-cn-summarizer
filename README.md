# Grok CN Summarizer

[![tests](https://github.com/skskk123456/grok-cn-summarizer/actions/workflows/test.yml/badge.svg)](https://github.com/skskk123456/grok-cn-summarizer/actions/workflows/test.yml)

一个刚起步的个人小项目：用 Grok API 把中文长文整理成简短摘要和要点列表。

这是我学习用 Grok 构建应用的第一个公开项目，目前处于早期阶段。目标是先做一个简单、能跑通的命令行工具，再根据实际使用反馈慢慢完善。

## 功能

- 读取中文文本：文件、标准输入，或直接输入网页链接
- 调用 Grok API 生成一句话摘要和关键要点
- 要点条数可调（1–10 条）
- 输出纯文本或 Markdown
- 模型可通过参数或环境变量配置
- 只使用 Python 标准库，无需安装第三方依赖

## 使用

需要先在 xAI 控制台创建 API key，并设置为环境变量（不要把 key 写进代码或提交到仓库）：

```bash
export XAI_API_KEY="your-api-key"
# 可选：指定模型，默认 grok-4.7
export XAI_MODEL="grok-4.7"

# 摘要本地文件
python3 summarizer.py examples/sample.txt

# 摘要网页
python3 summarizer.py --url https://example.com/article

# Markdown 输出，只要 3 条要点
cat article.txt | python3 summarizer.py --format markdown --points 3
```

查看全部参数：

```bash
python3 summarizer.py --help
```

## 测试

```bash
python3 -m unittest -v
```

测试使用 mock，不会真的调用 Grok API，也不需要 API key。每次 push 后 GitHub Actions 也会自动跑一遍。

## 说明

- API endpoint: `https://api.x.ai/v1/chat/completions`
- 输入文本超过 20000 字时会自动截断，避免请求过长。

## 后续计划

- [x] 支持直接输入网页链接
- [x] 支持输出 Markdown 格式
- [x] 增加简单的测试和 CI
- [ ] 支持把摘要保存到文件
- [ ] 支持英文文章翻译成中文摘要
