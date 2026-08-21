<div align="center">

# 🔍 ChatLens

### AI 對話記錄智慧分析與匯出工具

**Local-first · 零依賴 · 多平台 · 隱私優先**

[简体中文](README.md) | [繁體中文](README_zh_TW.md) | [English](README_en.md)

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-27%20passed-brightgreen.svg)]()
[![Zero Deps](https://img.shields.io/badge/dependencies-zero-orange.svg)]()

</div>

---

## 🎉 專案介紹

**ChatLens** 是一款本地優先的 AI 對話記錄智慧分析、視覺化與多格式匯出工具。只需一鍵匯入，即可將你在各大 AI 平台的對話記錄轉化為直觀的統計圖表、深度洞察和可分享的報告。

### 💡 解決的痛點

- 📦 **匯出格式混亂** — 各平台匯出格式不統一，難以歸檔和查閱
- 📊 **缺乏數據分析** — 只存了原始對話，無法了解自己的使用習慣和 Token 消耗
- 🔒 **隱私擔憂** — 第三方工具需要上傳對話數據到雲端，存在外洩風險
- 🔄 **跨平台整合** — 同時使用多個 AI 平台，對話分散在各處難以統一管理

### ✨ 自研差異化亮點

- **零第三方依賴** — 僅使用 Python 標準函式庫，`pip install` 都不需要，下載即執行
- **完全本地離線** — 所有解析和分析在本地完成，數據絕不上傳，隱私零風險
- **雙模式執行** — 既可以啟動美觀的 Web UI 互動操作，也可以用 CLI 指令一鍵批次處理
- **智慧平台辨識** — 自動偵測對話來源平台，解析失敗時智慧降級通用解析器
- **四格式匯出** — 支援 HTML 視覺化報告、Markdown、JSON、CSV 四種匯出格式

### 🌟 靈感來源

靈感來自 GitHub 熱門專案 `ai-data-extractor`（500+ Stars），在其基礎上進行了深度差異化自研：從單純的「提取工具」升級為「分析+視覺化+匯出」的完整工作台，新增了中文平台支援、Web UI、關鍵詞分析、時間分佈等核心能力。

---

## ✨ 核心特性

### 🌐 多平台支援

| 平台 | 狀態 | 說明 |
|------|------|------|
| 🟢 ChatGPT | ✅ 完整支援 | 官方匯出 JSON 格式 |
| 🟢 Claude | ✅ 完整支援 | Anthropic 匯出格式 |
| 🟢 Gemini | ✅ 完整支援 | Google Gemini 匯出 |
| 🟢 DeepSeek | ✅ 完整支援 | 深度求索對話記錄 |
| 🟢 豆包 | ✅ 完整支援 | 字節跳動豆包 AI |
| 🟢 Kimi | ✅ 完整支援 | 月之暗面 Kimi |
| 🟢 通義千問 | ✅ 完整支援 | 阿里通義千問 |
| 🟢 通用 JSON | ✅ 完整支援 | 自訂 JSON 格式 |
| 🟢 通用 Markdown | ✅ 完整支援 | 標準 Markdown 對話 |

### 📊 智慧分析維度

- **📈 概覽統計** — 對話數、訊息數、Token 估算、問答比
- **📱 平台分佈** — 各平台使用佔比和 Token 消耗對比
- **💰 Token 分析** — 總量、均值、中位數、P95、使用者/AI 佔比
- **⏰ 時間分析** — 按小時/星期/日期的活躍分佈，對話時長統計
- **🔤 關鍵詞提取** — 中英文高頻關鍵詞雲，自動過濾停用詞
- **💡 深度洞察** — 最長對話、最多訊息、平均回覆長度、問答比等智慧洞察
- **🤖 模型分佈** — 各 AI 模型使用頻次統計

### 🎨 美觀 Web UI

- 🌙 深色主題，護眼舒適
- 📊 即時圖表視覺化
- 📁 拖曳上傳，批次匯入
- 🔄 一鍵匯出四種格式
- 📱 響應式設計，行動裝置友善

### 🛡️ 隱私與安全

- 🔒 **100% 本地執行** — 無網路請求，無數據上傳
- 📦 **零依賴** — 不安裝任何第三方套件，減少供應鏈風險
- 🧹 **暫存檔自動清理** — 上傳檔案處理後立即刪除
- 📖 **開源透明** — 全部程式碼開源可審計

---

## 🚀 快速開始

### 📋 環境需求

- **Python**: >= 3.8（推薦 3.10+）
- **作業系統**: Windows / macOS / Linux 全平台相容
- **依賴**: 無！僅使用 Python 標準函式庫

### ⚡ 一鍵啟動（Web UI 模式）

```bash
# 複製專案
git clone https://github.com/your-username/ChatLens.git
cd ChatLens

# 直接執行（自動開啟瀏覽器）
python3 chatlens.py

# 或指定連接埠
python3 chatlens.py serve --port 9000

# 不自動開啟瀏覽器
python3 chatlens.py serve --no-browser
```

啟動後存取 `http://127.0.0.1:8765` 即可使用。

### 💻 CLI 命令列模式

```bash
# 分析單一檔案，匯出全部格式
python3 chatlens.py analyze chatgpt_export.json

# 指定平台和輸出目錄
python3 chatlens.py analyze claude.json --platform claude --output ./reports

# 只匯出 HTML 和 Markdown
python3 chatlens.py analyze conversation.json --format html,markdown

# 分析 Markdown 格式對話
python3 chatlens.py analyze dialogue.md --platform generic_markdown

# 檢視版本
python3 chatlens.py version

# 檢視說明
python3 chatlens.py --help
```

### 📦 無需安裝

ChatLens 是單檔案應用，你甚至可以只下載 `chatlens.py` 一個檔案就直接執行：

```bash
curl -O https://raw.githubusercontent.com/your-username/ChatLens/main/chatlens.py
python3 chatlens.py
```

---

## 📖 詳細使用指南

### 📤 如何取得各平台的對話匯出檔案

#### ChatGPT
1. 登入 ChatGPT → 點擊左下角頭像 → **Settings**
2. 進入 **Data controls** → 點擊 **Export data**
3. 等待郵件通知，下載 ZIP 壓縮檔
4. 解壓縮後找到 `conversations.json` 檔案

#### Claude
1. 登入 Claude.ai → 點擊左下角頭像 → **Settings**
2. 找到 **Export** 選項 → 點擊 **Export conversations**
3. 下載匯出檔案

#### 通用 JSON 格式

如果你的對話數據不是上述平台格式，可以使用通用 JSON 解析器。支援以下結構：

```json
[
  {
    "id": "conv_001",
    "title": "我的對話標題",
    "created_at": "2026-08-20T10:00:00Z",
    "messages": [
      {"role": "user", "content": "你好", "timestamp": 1755667200},
      {"role": "assistant", "content": "你好！有什麼可以幫你的？", "timestamp": 1755667300}
    ]
  }
]
```

#### 通用 Markdown 格式

也可以使用簡單的 Markdown 格式記錄對話：

```markdown
# 對話標題

**使用者**: 你好，請問 Python 怎麼學？

**助手**: 學習 Python 可以從以下幾個方面入手...

**使用者**: 謝謝！
```

### 🖱️ Web UI 操作指南

1. **上傳檔案** — 拖曳檔案到上傳區域，或點擊選擇檔案（支援批次）
2. **選擇平台** — 下拉選單選擇對話來源平台，或保持「自動偵測」
3. **檢視分析** — 上傳後自動展示統計卡片、平台分佈、活躍時段、關鍵詞雲
4. **匯出報告** — 點擊頂部匯出按鈕，選擇 HTML/Markdown/JSON/CSV 格式
5. **清空數據** — 點擊「清空」按鈕重置所有已載入數據

### ⚙️ CLI 參數說明

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `serve` | 啟動 Web UI 伺服器 | - |
| `--host` | 監聽位址 | `127.0.0.1` |
| `--port` | 監聽連接埠 | `8765` |
| `--no-browser` | 不自動開啟瀏覽器 | `false` |
| `analyze <file>` | 分析指定檔案 | - |
| `--platform, -p` | 平台類型 | `auto` |
| `--output, -o` | 輸出目錄 | `.` |
| `--format, -f` | 匯出格式（逗號分隔） | `html,markdown,json` |

### 🎯 典型使用場景

**場景一：個人 AI 使用複盤**
> 每月匯出各平台對話記錄，用 ChatLens 分析 Token 消耗分佈和活躍時段，最佳化 AI 使用效率和費用。

**場景二：團隊知識沉澱**
> 將團隊與 AI 的技術對話批次匯出，產生 HTML 報告歸檔，提取高頻技術關鍵詞形成知識庫索引。

**場景三：研究數據收集**
> 研究者收集大量 AI 對話樣本，用 CLI 批次處理產生結構化 JSON/CSV，用於後續量化分析。

**場景四：隱私敏感場景**
> 企業內部或涉密環境下，完全離線執行分析工具，對話數據不出本機即可完成統計和報告產生。

---

## 💡 設計思路與迭代規劃

### 🏗️ 技術架構

```
ChatLens/
├── chatlens.py              # 主程式（單檔案，包含所有模組）
│   ├── 數據模型層            # Message / Conversation 統一數據結構
│   ├── 解析引擎層            # 多平台對話格式解析器
│   ├── 分析引擎層            # 統計分析 + 關鍵詞提取 + 洞察產生
│   ├── 匯出引擎層            # HTML / Markdown / JSON / CSV 匯出
│   ├── Web 服務層            # 本地 HTTP 伺服器 + REST API
│   └── CLI 入口層            # 命令列參數解析與排程
├── examples/                 # 範例對話檔案
├── tests/                    # 單元測試
├── requirements.txt          # 依賴說明（無第三方依賴）
├── .gitignore
├── LICENSE
└── README.md
```

### 🤔 技術選型原因

| 決策 | 原因 |
|------|------|
| **純 Python 標準函式庫** | 零安裝成本，跨平台相容，減少供應鏈安全風險 |
| **單檔案架構** | 下載即用，便於分發，降低使用者使用門檻 |
| **內嵌 HTML/CSS/JS** | Web UI 零外部依賴，離線可用，無 CDN 載入 |
| **HTTP 標準函式庫伺服器** | 無需 Flask/FastAPI，輕量高效，適合本地單使用者場景 |
| **簡易中文分詞** | 不依賴 jieba，用 n-gram 方式提取中文詞組，保持零依賴 |

### 🗺️ 後續迭代計畫

- [ ] **v1.1** — 新增對話內容全文搜尋和標籤篩選
- [ ] **v1.1** — 支援對話內容摘要產生（本地小模型）
- [ ] **v1.2** — 新增 Token 費用估算（支援各平台定價配置）
- [ ] **v1.2** — 支援匯出 PDF 格式報告
- [ ] **v1.3** — 對話時間線視覺化（甘特圖/熱力圖）
- [ ] **v1.3** — 多檔案合併分析與對比
- [ ] **v1.4** — 可選 jieba 分詞增強（自動偵測，按需啟用）
- [ ] **v1.4** — 支援更多平台（文心一言、訊飛星火、Claude Code 等）

### 🤝 社群貢獻方向

- 新增平台解析器（參考 `CONTRIBUTING.md`）
- 最佳化前端視覺化圖表
- 補充更多範例檔案和測試用例
- 改進中文分詞演算法精度
- 翻譯更多語言版本的文件

---

## 📦 打包與部署指南

### 🐍 作為 Python 指令碼執行（推薦）

ChatLens 是純 Python 指令碼，無需打包即可在任何安裝了 Python 3.8+ 的系統上執行：

```bash
# Windows
python chatlens.py

# macOS / Linux
python3 chatlens.py
```

### 📦 打包為獨立可執行檔案

如需分發為無 Python 環境也能執行的可執行檔案，可使用 PyInstaller：

```bash
# 安裝 PyInstaller
pip install pyinstaller

# 打包為單檔案
pyinstaller --onefile --name ChatLens chatlens.py

# 產物位於 dist/ 目錄
# Windows: dist/ChatLens.exe
# macOS: dist/ChatLens
# Linux: dist/ChatLens
```

> ⚠️ 注意：PyInstaller 打包後檔案體積約 15-25MB，且需要在對應平台上分別打包。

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

### 🌐 相容環境

| 環境 | 相容性 | 說明 |
|------|--------|------|
| Windows 10/11 | ✅ 完全相容 | Python 3.8+ |
| macOS 12+ | ✅ 完全相容 | Python 3.8+（含 Apple Silicon） |
| Ubuntu 20.04+ | ✅ 完全相容 | Python 3.8+ |
| CentOS 8+ | ✅ 完全相容 | Python 3.8+ |
| Docker | ✅ 完全相容 | 基於 python:slim 映像 |
| Termux (Android) | ⚠️ 部分相容 | CLI 模式可用，Web UI 需手動存取 |

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！詳細規範請參閱 [CONTRIBUTING.md](CONTRIBUTING.md)。

### 🚀 快速參與

1. **Fork** 本專案
2. 建立特性分支：`git checkout -b feat/your-feature`
3. 提交程式碼：`git commit -m 'feat: 新增功能'`
4. 推送分支：`git push origin feat/your-feature`
5. 發起 **Pull Request**

### 📝 提交規範

遵循 Angular Commit Message Conventions：

- `feat:` 新功能
- `fix:` 修復 Bug
- `docs:` 文件更新
- `refactor:` 程式碼重構
- `perf:` 效能最佳化
- `test:` 測試相關

### 🧪 執行測試

```bash
python3 -m pytest tests/ -v
```

---

## 📄 開源協議說明

本專案基於 **MIT License** 開源協議發布。

### MIT 協議核心要點

- ✅ **商業使用** — 可用於商業專案
- ✅ **修改分發** — 可修改程式碼並分發
- ✅ **私有使用** — 可私有使用和修改
- ⚠️ **包含版權聲明** — 分發時需保留原始版權和許可聲明
- ⚠️ **無擔保** — 軟體按「原樣」提供，作者不承擔任何責任

完整協議文字請參閱 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**如果 ChatLens 對你有幫助，請給個 ⭐ Star 支持！**

Made with ❤️ by ChatLens Team

</div>
