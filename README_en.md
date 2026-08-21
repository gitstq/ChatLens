<div align="center">

# 🔍 ChatLens

### AI Conversation Intelligence Analysis & Export Toolkit

**Local-first · Zero-dependency · Multi-platform · Privacy-first**

[简体中文](README.md) | [繁體中文](README_zh_TW.md) | [English](README_en.md)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen.svg)]()
[![Zero Deps](https://img.shields.io/badge/dependencies-zero-orange.svg)]()

</div>

---

## 🎉 Introduction

**ChatLens** is a local-first AI conversation analysis, visualization, and multi-format export toolkit. With a single import, transform your conversation history from any AI platform into intuitive charts, deep insights, and shareable reports.

### 💡 Problems Solved

- 📦 **Inconsistent export formats** — Every platform exports differently, making archiving and review painful
- 📊 **No data analysis** — Raw conversations sit unused, with no visibility into usage patterns or token spend
- 🔒 **Privacy concerns** — Third-party tools require uploading conversations to the cloud, risking data leaks
- 🔄 **Fragmented across platforms** — Using multiple AI services means conversations are scattered everywhere

### ✨ Differentiated Features

- **Zero third-party dependencies** — Pure Python standard library only. No `pip install` needed. Download and run.
- **Fully local & offline** — All parsing and analysis runs on your machine. Data never leaves your device.
- **Dual-mode operation** — Beautiful interactive Web UI, or powerful CLI for batch processing and scripting.
- **Smart platform detection** — Auto-detects the source platform, with intelligent fallback to generic parsers.
- **Four export formats** — HTML visual reports, Markdown, JSON, and CSV.

### 🌟 Inspiration

Inspired by the trending GitHub project `ai-data-extractor` (500+ Stars), ChatLens goes far beyond simple extraction. It's a complete "analysis + visualization + export" workstation with Chinese platform support, a built-in Web UI, keyword analysis, and time-based distribution insights.

---

## ✨ Core Features

### 🌐 Multi-Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| 🟢 ChatGPT | ✅ Full Support | Official JSON export format |
| 🟢 Claude | ✅ Full Support | Anthropic export format |
| 🟢 Gemini | ✅ Full Support | Google Gemini export |
| 🟢 DeepSeek | ✅ Full Support | DeepSeek conversation records |
| 🟢 Doubao | ✅ Full Support | ByteDance Doubao AI |
| 🟢 Kimi | ✅ Full Support | Moonshot Kimi |
| 🟢 Tongyi Qianwen | ✅ Full Support | Alibaba Tongyi Qianwen |
| 🟢 Generic JSON | ✅ Full Support | Custom JSON format |
| 🟢 Generic Markdown | ✅ Full Support | Standard Markdown dialogues |

### 📊 Analysis Dimensions

- **📈 Overview stats** — Conversation count, message count, token estimates, Q&A ratio
- **📱 Platform distribution** — Usage share and token consumption per platform
- **💰 Token analysis** — Total, average, median, P95, user/AI breakdown
- **⏰ Time analysis** — Hourly/weekly/daily activity distribution, conversation duration stats
- **🔤 Keyword extraction** — Bilingual high-frequency keyword cloud with automatic stop-word filtering
- **💡 Deep insights** — Longest conversation, most messages, avg reply length, Q&A ratio, and more
- **🤖 Model distribution** — Usage frequency across different AI models

### 🎨 Beautiful Web UI

- 🌙 Dark theme, easy on the eyes
- 📊 Real-time chart visualization
- 📁 Drag-and-drop upload, batch import
- 🔄 One-click export in four formats
- 📱 Responsive design, mobile-friendly

### 🛡️ Privacy & Security

- 🔒 **100% local execution** — No network requests, no data upload
- 📦 **Zero dependencies** — No third-party packages, minimal supply-chain risk
- 🧹 **Auto temp cleanup** — Uploaded files are deleted immediately after processing
- 📖 **Open & transparent** — Fully open-source and auditable

---

## 🚀 Quick Start

### 📋 Requirements

- **Python**: >= 3.8 (3.10+ recommended)
- **OS**: Windows / macOS / Linux — all fully compatible
- **Dependencies**: None! Pure Python standard library

### ⚡ One-Click Launch (Web UI Mode)

```bash
# Clone the repository
git clone https://github.com/your-username/ChatLens.git
cd ChatLens

# Run directly (auto-opens browser)
python3 chatlens.py

# Or specify a custom port
python3 chatlens.py serve --port 9000

# Don't auto-open browser
python3 chatlens.py serve --no-browser
```

Then visit `http://127.0.0.1:8765` in your browser.

### 💻 CLI Command-Line Mode

```bash
# Analyze a single file, export all formats
python3 chatlens.py analyze chatgpt_export.json

# Specify platform and output directory
python3 chatlens.py analyze claude.json --platform claude --output ./reports

# Export only HTML and Markdown
python3 chatlens.py analyze conversation.json --format html,markdown

# Analyze a Markdown-format dialogue
python3 chatlens.py analyze dialogue.md --platform generic_markdown

# Check version
python3 chatlens.py version

# Show help
python3 chatlens.py --help
```

### 📦 No Installation Required

ChatLens is a single-file application. You can download just `chatlens.py` and run it immediately:

```bash
curl -O https://raw.githubusercontent.com/your-username/ChatLens/main/chatlens.py
python3 chatlens.py
```

---

## 📖 Usage Guide

### 📤 How to Export Conversations from Each Platform

#### ChatGPT
1. Log in to ChatGPT → Click your avatar (bottom-left) → **Settings**
2. Go to **Data controls** → Click **Export data**
3. Wait for the email notification, then download the ZIP archive
4. Extract and locate the `conversations.json` file

#### Claude
1. Log in to Claude.ai → Click your avatar (bottom-left) → **Settings**
2. Find the **Export** option → Click **Export conversations**
3. Download the exported file

#### Generic JSON Format

If your data isn't from a supported platform, use the generic JSON parser. It accepts this structure:

```json
[
  {
    "id": "conv_001",
    "title": "My Conversation Title",
    "created_at": "2026-08-20T10:00:00Z",
    "messages": [
      {"role": "user", "content": "Hello", "timestamp": 1755667200},
      {"role": "assistant", "content": "Hi! How can I help you?", "timestamp": 1755667300}
    ]
  }
]
```

#### Generic Markdown Format

You can also use a simple Markdown format for dialogues:

```markdown
# Conversation Title

**User**: Hello, how do I learn Python?

**Assistant**: Learning Python can start with these key areas...

**User**: Thanks!
```

### 🖱️ Web UI Walkthrough

1. **Upload files** — Drag and drop files into the upload zone, or click to select (batch supported)
2. **Select platform** — Choose the source platform from the dropdown, or keep "Auto-detect"
3. **View analysis** — After upload, see stat cards, platform distribution, activity patterns, and keyword cloud
4. **Export reports** — Click the export buttons at the top to download HTML/Markdown/JSON/CSV
5. **Clear data** — Click "Clear" to reset all loaded data

### ⚙️ CLI Reference

| Parameter | Description | Default |
|-----------|-------------|---------|
| `serve` | Start the Web UI server | - |
| `--host` | Listen address | `127.0.0.1` |
| `--port` | Listen port | `8765` |
| `--no-browser` | Don't auto-open browser | `false` |
| `analyze <file>` | Analyze a specific file | - |
| `--platform, -p` | Platform type | `auto` |
| `--output, -o` | Output directory | `.` |
| `--format, -f` | Export formats (comma-separated) | `html,markdown,json` |

### 🎯 Typical Use Cases

**Use Case 1: Personal AI Usage Review**
> Export conversations from all platforms each month. Use ChatLens to analyze token distribution and activity patterns, then optimize your AI usage efficiency and spending.

**Use Case 2: Team Knowledge Capture**
> Batch-export team technical conversations with AI. Generate HTML reports for archiving and extract high-frequency technical keywords to build a knowledge base index.

**Use Case 3: Research Data Collection**
> Researchers collect large volumes of AI conversation samples. Use the CLI for batch processing to generate structured JSON/CSV for subsequent quantitative analysis.

**Use Case 4: Privacy-Sensitive Environments**
> In enterprise or classified environments, run the analysis tool completely offline. Conversation data never leaves the local machine while still generating full statistics and reports.

---

## 💡 Design Philosophy & Roadmap

### 🏗️ Architecture

```
ChatLens/
├── chatlens.py              # Main program (single file, all modules)
│   ├── Data Model Layer      # Message / Conversation unified structures
│   ├── Parser Engine         # Multi-platform conversation format parsers
│   ├── Analysis Engine       # Stats + keyword extraction + insight generation
│   ├── Export Engine         # HTML / Markdown / JSON / CSV exporters
│   ├── Web Server Layer      # Local HTTP server + REST API
│   └── CLI Entry Layer       # Command-line argument parsing & dispatch
├── examples/                 # Sample conversation files
├── tests/                    # Unit tests
├── requirements.txt          # Dependency notes (no third-party deps)
├── .gitignore
├── LICENSE
└── README.md
```

### 🤔 Technology Decisions

| Decision | Rationale |
|----------|-----------|
| **Pure Python stdlib** | Zero install cost, cross-platform, minimal supply-chain risk |
| **Single-file architecture** | Download-and-run, easy to distribute, low barrier to entry |
| **Embedded HTML/CSS/JS** | Zero external dependencies for Web UI, works offline, no CDN |
| **stdlib HTTP server** | No Flask/FastAPI needed, lightweight, perfect for local single-user |
| **Simple Chinese tokenization** | No jieba dependency — uses n-gram extraction to stay zero-dep |

### 🗺️ Roadmap

- [ ] **v1.1** — Full-text conversation search and tag filtering
- [ ] **v1.1** — Conversation summary generation (local small models)
- [ ] **v1.2** — Token cost estimation (configurable per-platform pricing)
- [ ] **v1.2** — PDF report export support
- [ ] **v1.3** — Conversation timeline visualization (Gantt/heatmap)
- [ ] **v1.3** — Multi-file merge analysis and comparison
- [ ] **v1.4** — Optional jieba enhancement (auto-detect, enable on demand)
- [ ] **v1.4** — More platforms (ERNIE, SparkDesk, Claude Code, etc.)

### 🤝 Contribution Areas

- New platform parsers (see `CONTRIBUTING.md`)
- Frontend visualization improvements
- More sample files and test cases
- Chinese tokenization algorithm improvements
- Translations for additional language versions

---

## 📦 Packaging & Deployment

### 🐍 Run as Python Script (Recommended)

ChatLens is a pure Python script. No packaging needed — it runs on any system with Python 3.8+:

```bash
# Windows
python chatlens.py

# macOS / Linux
python3 chatlens.py
```

### 📦 Package as Standalone Executable

To distribute a binary that runs without Python installed, use PyInstaller:

```bash
# Install PyInstaller
pip install pyinstaller

# Package as single file
pyinstaller --onefile --name ChatLens chatlens.py

# Output in dist/ directory
# Windows: dist/ChatLens.exe
# macOS: dist/ChatLens
# Linux: dist/ChatLens
```

> ⚠️ Note: PyInstaller packages are ~15-25MB and must be built on each target platform separately.

### 🐳 Docker Deployment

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

### 🌐 Compatibility Matrix

| Environment | Compatibility | Notes |
|-------------|---------------|-------|
| Windows 10/11 | ✅ Full | Python 3.8+ |
| macOS 12+ | ✅ Full | Python 3.8+ (incl. Apple Silicon) |
| Ubuntu 20.04+ | ✅ Full | Python 3.8+ |
| CentOS 8+ | ✅ Full | Python 3.8+ |
| Docker | ✅ Full | Based on python:slim image |
| Termux (Android) | ⚠️ Partial | CLI works, Web UI needs manual access |

---

## 🤝 Contributing

We welcome all forms of contribution! See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

### 🚀 Quick Start

1. **Fork** this repository
2. Create a feature branch: `git checkout -b feat/your-feature`
3. Commit your changes: `git commit -m 'feat: add new feature'`
4. Push to the branch: `git push origin feat/your-feature`
5. Open a **Pull Request**

### 📝 Commit Convention

Follow Angular Commit Message Conventions:

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `perf:` Performance optimization
- `test:` Test-related

### 🧪 Running Tests

```bash
python3 -m pytest tests/ -v
```

---

## 📄 License

This project is released under the **MIT License**.

### Key Terms

- ✅ **Commercial use** — Can be used in commercial projects
- ✅ **Modification & distribution** — Can modify and redistribute the code
- ✅ **Private use** — Can use and modify privately
- ⚠️ **License & copyright notice** — Must retain original copyright and license notices
- ⚠️ **No warranty** — Software is provided "as is" without any warranty

See the [LICENSE](LICENSE) file for the full text.

---

<div align="center">

**If ChatLens helped you, please give it a ⭐ Star!**

Made with ❤️ by ChatLens Team

</div>
