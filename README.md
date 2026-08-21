<div align="center">

# 🔍 ChatLens

### AI 对话记录智能分析与导出工具

**Local-first · 零依赖 · 多平台 · 隐私优先**

[简体中文](README.md) | [繁體中文](README_zh_TW.md) | [English](README_en.md)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen.svg)]()
[![Zero Deps](https://img.shields.io/badge/dependencies-zero-orange.svg)]()

</div>

---

## 🎉 项目介绍

**ChatLens** 是一款本地优先的 AI 对话记录智能分析、可视化与多格式导出工具。只需一键导入，即可将你在各大 AI 平台的对话记录转化为直观的统计图表、深度洞察和可分享的报告。

### 💡 解决的痛点

- 📦 **导出格式混乱** — 各平台导出格式不统一，难以归档和查阅
- 📊 **缺乏数据分析** — 只存了原始对话，无法了解自己的使用习惯和 Token 消耗
- 🔒 **隐私担忧** — 第三方工具需要上传对话数据到云端，存在泄露风险
- 🔄 **跨平台整合** — 同时使用多个 AI 平台，对话分散在各处难以统一管理

### ✨ 自研差异化亮点

- **零第三方依赖** — 仅使用 Python 标准库，`pip install` 都不需要，下载即运行
- **完全本地离线** — 所有解析和分析在本地完成，数据绝不上传，隐私零风险
- **双模式运行** — 既可以启动美观的 Web UI 交互操作，也可以用 CLI 命令一键批处理
- **智能平台识别** — 自动检测对话来源平台，解析失败时智能回退通用解析器
- **四格式导出** — 支持 HTML 可视化报告、Markdown、JSON、CSV 四种导出格式

### 🌟 灵感来源

灵感来自 GitHub 热门项目 `ai-data-extractor`（500+ Stars），在其基础上进行了深度差异化自研：从单纯的"提取工具"升级为"分析+可视化+导出"的完整工作台，新增了中文平台支持、Web UI、关键词分析、时间分布等核心能力。

---

## ✨ 核心特性

### 🌐 多平台支持

| 平台 | 状态 | 说明 |
|------|------|------|
| 🟢 ChatGPT | ✅ 完整支持 | 官方导出 JSON 格式 |
| 🟢 Claude | ✅ 完整支持 | Anthropic 导出格式 |
| 🟢 Gemini | ✅ 完整支持 | Google Gemini 导出 |
| 🟢 DeepSeek | ✅ 完整支持 | 深度求索对话记录 |
| 🟢 豆包 | ✅ 完整支持 | 字节跳动豆包 AI |
| 🟢 Kimi | ✅ 完整支持 | 月之暗面 Kimi |
| 🟢 通义千问 | ✅ 完整支持 | 阿里通义千问 |
| 🟢 通用 JSON | ✅ 完整支持 | 自定义 JSON 格式 |
| 🟢 通用 Markdown | ✅ 完整支持 | 标准 Markdown 对话 |

### 📊 智能分析维度

- **📈 概览统计** — 对话数、消息数、Token 估算、问答比
- **📱 平台分布** — 各平台使用占比和 Token 消耗对比
- **💰 Token 分析** — 总量、均值、中位数、P95、用户/AI 占比
- **⏰ 时间分析** — 按小时/星期/日期的活跃分布，对话时长统计
- **🔤 关键词提取** — 中英文高频关键词云，自动过滤停用词
- **💡 深度洞察** — 最长对话、最多消息、平均回复长度、问答比等智能洞察
- **🤖 模型分布** — 各 AI 模型使用频次统计

### 🎨 美观 Web UI

- 🌙 深色主题，护眼舒适
- 📊 实时图表可视化
- 📁 拖拽上传，批量导入
- 🔄 一键导出四种格式
- 📱 响应式设计，移动端友好

### 🛡️ 隐私与安全

- 🔒 **100% 本地运行** — 无网络请求，无数据上传
- 📦 **零依赖** — 不安装任何第三方包，减少供应链风险
- 🧹 **临时文件自动清理** — 上传文件处理后立即删除
- 📖 **开源透明** — 全部代码开源可审计

---

## 🚀 快速开始

### 📋 环境要求

- **Python**: >= 3.8（推荐 3.10+）
- **操作系统**: Windows / macOS / Linux 全平台兼容
- **依赖**: 无！仅使用 Python 标准库

### ⚡ 一键启动（Web UI 模式）

```bash
# 克隆仓库
git clone https://github.com/your-username/ChatLens.git
cd ChatLens

# 直接运行（自动打开浏览器）
python3 chatlens.py

# 或指定端口
python3 chatlens.py serve --port 9000

# 不自动打开浏览器
python3 chatlens.py serve --no-browser
```

启动后访问 `http://127.0.0.1:8765` 即可使用。

### 💻 CLI 命令行模式

```bash
# 分析单个文件，导出全部格式
python3 chatlens.py analyze chatgpt_export.json

# 指定平台和输出目录
python3 chatlens.py analyze claude.json --platform claude --output ./reports

# 只导出 HTML 和 Markdown
python3 chatlens.py analyze conversation.json --format html,markdown

# 分析 Markdown 格式对话
python3 chatlens.py analyze dialogue.md --platform generic_markdown

# 查看版本
python3 chatlens.py version

# 查看帮助
python3 chatlens.py --help
```

### 📦 无需安装

ChatLens 是单文件应用，你甚至可以只下载 `chatlens.py` 一个文件就直接运行：

```bash
curl -O https://raw.githubusercontent.com/your-username/ChatLens/main/chatlens.py
python3 chatlens.py
```

---

## 📖 详细使用指南

### 📤 如何获取各平台的对话导出文件

#### ChatGPT
1. 登录 ChatGPT → 点击左下角头像 → **Settings**
2. 进入 **Data controls** → 点击 **Export data**
3. 等待邮件通知，下载 ZIP 压缩包
4. 解压后找到 `conversations.json` 文件

#### Claude
1. 登录 Claude.ai → 点击左下角头像 → **Settings**
2. 找到 **Export** 选项 → 点击 **Export conversations**
3. 下载导出文件

#### 通用 JSON 格式

如果你的对话数据不是上述平台格式，可以使用通用 JSON 解析器。支持以下结构：

```json
[
  {
    "id": "conv_001",
    "title": "我的对话标题",
    "created_at": "2026-08-20T10:00:00Z",
    "messages": [
      {"role": "user", "content": "你好", "timestamp": 1755667200},
      {"role": "assistant", "content": "你好！有什么可以帮你的？", "timestamp": 1755667300}
    ]
  }
]
```

#### 通用 Markdown 格式

也可以使用简单的 Markdown 格式记录对话：

```markdown
# 对话标题

**用户**: 你好，请问 Python 怎么学？

**助手**: 学习 Python 可以从以下几个方面入手...

**用户**: 谢谢！
```

### 🖱️ Web UI 操作指南

1. **上传文件** — 拖拽文件到上传区域，或点击选择文件（支持批量）
2. **选择平台** — 下拉菜单选择对话来源平台，或保持"自动检测"
3. **查看分析** — 上传后自动展示统计卡片、平台分布、活跃时段、关键词云
4. **导出报告** — 点击顶部导出按钮，选择 HTML/Markdown/JSON/CSV 格式
5. **清空数据** — 点击"清空"按钮重置所有已加载数据

### ⚙️ CLI 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `serve` | 启动 Web UI 服务器 | - |
| `--host` | 监听地址 | `127.0.0.1` |
| `--port` | 监听端口 | `8765` |
| `--no-browser` | 不自动打开浏览器 | `false` |
| `analyze <file>` | 分析指定文件 | - |
| `--platform, -p` | 平台类型 | `auto` |
| `--output, -o` | 输出目录 | `.` |
| `--format, -f` | 导出格式（逗号分隔） | `html,markdown,json` |

### 🎯 典型使用场景

**场景一：个人 AI 使用复盘**
> 每月导出各平台对话记录，用 ChatLens 分析 Token 消耗分布和活跃时段，优化 AI 使用效率和费用。

**场景二：团队知识沉淀**
> 将团队与 AI 的技术对话批量导出，生成 HTML 报告归档，提取高频技术关键词形成知识库索引。

**场景三：研究数据收集**
> 研究者收集大量 AI 对话样本，用 CLI 批量处理生成结构化 JSON/CSV，用于后续量化分析。

**场景四：隐私敏感场景**
> 企业内部或涉密环境下，完全离线运行分析工具，对话数据不出本机即可完成统计和报告生成。

---

## 💡 设计思路与迭代规划

### 🏗️ 技术架构

```
ChatLens/
├── chatlens.py              # 主程序（单文件，包含所有模块）
│   ├── 数据模型层            # Message / Conversation 统一数据结构
│   ├── 解析引擎层            # 多平台对话格式解析器
│   ├── 分析引擎层            # 统计分析 + 关键词提取 + 洞察生成
│   ├── 导出引擎层            # HTML / Markdown / JSON / CSV 导出
│   ├── Web 服务层            # 本地 HTTP 服务器 + REST API
│   └── CLI 入口层            # 命令行参数解析与调度
├── examples/                 # 示例对话文件
├── tests/                    # 单元测试
├── requirements.txt          # 依赖说明（无第三方依赖）
├── .gitignore
├── LICENSE
└── README.md
```

### 🤔 技术选型原因

| 决策 | 原因 |
|------|------|
| **纯 Python 标准库** | 零安装成本，跨平台兼容，减少供应链安全风险 |
| **单文件架构** | 下载即用，便于分发，降低用户使用门槛 |
| **内嵌 HTML/CSS/JS** | Web UI 零外部依赖，离线可用，无 CDN 加载 |
| **HTTP 标准库服务器** | 无需 Flask/FastAPI，轻量高效，适合本地单用户场景 |
| **简易中文分词** | 不依赖 jieba，用 n-gram 方式提取中文词组，保持零依赖 |

### 🗺️ 后续迭代计划

- [ ] **v1.1** — 新增对话内容全文搜索和标签筛选
- [ ] **v1.1** — 支持对话内容摘要生成（本地小模型）
- [ ] **v1.2** — 新增 Token 费用估算（支持各平台定价配置）
- [ ] **v1.2** — 支持导出 PDF 格式报告
- [ ] **v1.3** — 对话时间线可视化（甘特图/热力图）
- [ ] **v1.3** — 多文件合并分析与对比
- [ ] **v1.4** — 可选 jieba 分词增强（自动检测，按需启用）
- [ ] **v1.4** — 支持更多平台（文心一言、讯飞星火、Claude Code 等）

### 🤝 社区贡献方向

- 新增平台解析器（参考 `CONTRIBUTING.md`）
- 优化前端可视化图表
- 补充更多示例文件和测试用例
- 改进中文分词算法精度
- 翻译更多语言版本的文档

---

## 📦 打包与部署指南

### 🐍 作为 Python 脚本运行（推荐）

ChatLens 是纯 Python 脚本，无需打包即可在任何安装了 Python 3.8+ 的系统上运行：

```bash
# Windows
python chatlens.py

# macOS / Linux
python3 chatlens.py
```

### 📦 打包为独立可执行文件

如需分发为无 Python 环境也能运行的可执行文件，可使用 PyInstaller：

```bash
# 安装 PyInstaller
pip install pyinstaller

# 打包为单文件
pyinstaller --onefile --name ChatLens chatlens.py

# 产物位于 dist/ 目录
# Windows: dist/ChatLens.exe
# macOS: dist/ChatLens
# Linux: dist/ChatLens
```

> ⚠️ 注意：PyInstaller 打包后文件体积约 15-25MB，且需要在对应平台上分别打包。

### 🐳 Docker 部署

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY chatlens.py .
EXPOSE 8765
CMD ["python", "chatlens.py", "serve", "--host", "0.0.0.0", "--port", "8765", "--no-browser"]
```

```bash
docker build -t chatlens .
docker run -p 8765:8765 -v ./data:/app/data chatlens
```

### 🌐 兼容环境

| 环境 | 兼容性 | 说明 |
|------|--------|------|
| Windows 10/11 | ✅ 完全兼容 | Python 3.8+ |
| macOS 12+ | ✅ 完全兼容 | Python 3.8+（含 Apple Silicon） |
| Ubuntu 20.04+ | ✅ 完全兼容 | Python 3.8+ |
| CentOS 8+ | ✅ 完全兼容 | Python 3.8+ |
| Docker | ✅ 完全兼容 | 基于 python:slim 镜像 |
| Termux (Android) | ⚠️ 部分兼容 | CLI 模式可用，Web UI 需手动访问 |

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！详细规范请参阅 [CONTRIBUTING.md](CONTRIBUTING.md)。

### 🚀 快速参与

1. **Fork** 本仓库
2. 创建特性分支：`git checkout -b feat/your-feature`
3. 提交代码：`git commit -m 'feat: 添加新功能'`
4. 推送分支：`git push origin feat/your-feature`
5. 发起 **Pull Request**

### 📝 提交规范

遵循 Angular Commit Message Conventions：

- `feat:` 新功能
- `fix:` 修复 Bug
- `docs:` 文档更新
- `refactor:` 代码重构
- `perf:` 性能优化
- `test:` 测试相关

### 🧪 运行测试

```bash
python3 -m pytest tests/ -v
```

---

## 📄 开源协议说明

本项目基于 **MIT License** 开源协议发布。

### MIT 协议核心要点

- ✅ **商业使用** — 可用于商业项目
- ✅ **修改分发** — 可修改代码并分发
- ✅ **私有使用** — 可私有使用和修改
- ⚠️ **包含版权声明** — 分发时需保留原始版权和许可声明
- ⚠️ **无担保** — 软件按"原样"提供，作者不承担任何责任

完整协议文本请参阅 [LICENSE](LICENSE) 文件。

---

<div align="center">

**如果 ChatLens 对你有帮助，请给个 ⭐ Star 支持！**

Made with ❤️ by ChatLens Team

</div>
