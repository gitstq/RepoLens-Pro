# 🔍 RepoLens Pro

**AI驅動的Git倉庫智慧分析儀表盤**

🇺🇸 [English](README.md) | 🇨🇳 [简体中文](README.zh-CN.md) | 🇭🇰 繁體中文

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Tests-67%20Passed-brightgreen.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="Version">
</p>

---

## 🎉 專案介紹

RepoLens Pro 是一款**輕量級、零依賴**的終端Git倉庫智慧分析儀表盤。它能將原始的Git資料轉化為美觀、直觀、可操作的分析洞察——一切都在你的終端中完成。

**為什麼選擇 RepoLens Pro？**

- 🚫 **厭倦了臃腫的工具？** 不需要 Node.js、Docker 或複雜的配置，只需 Python 3.8+ 和 Git。
- 📊 **想一眼看透倉庫全貌？** 儀表盤提供貢獻者畫像、程式碼統計、分支健康度、提交模式——一屏盡覽。
- 🔍 **需要匯出報告？** 一條命令即可生成 JSON 或 Markdown 格式的分析報告。
- 🎨 **追求終端美學？** ANSI 驅動的表格、柱狀圖、熱力圖和迷你折線圖，讓資料栩栩如生。

**靈感來源**：GitHub Trending 上 AI 驅動的開發者效率工具持續升溫，RepoLens Pro 聚焦於最核心的需求——**快速、清晰、美觀的倉庫洞察**，零負擔上手。

---

## ✨ 核心特性

| 特性 | 描述 |
|---|---|
| 📊 **互動式儀表盤** | 全屏終端儀表盤，多面板分析檢視 |
| 👥 **貢獻者畫像** | 活躍時段分析、專長領域、貢獻趨勢 |
| 📈 **程式碼統計** | 語言分佈、目錄分析、檔案大小分佈 |
| 🌿 **分支健康度** | 活躍/過期分支偵測、合併狀態概覽 |
| 🔥 **提交熱力圖** | 視覺化提交頻率圖（類似 GitHub 貢獻圖） |
| ⏰ **時間分析** | 按小時/星期/月份的提交分佈模式 |
| 📋 **報告匯出** | JSON 和 Markdown 格式報告生成 |
| 🚀 **零外部依賴** | 純 Python 標準庫——無需 pip install |
| 🎨 **富文本終端UI** | ANSI 彩色表格、柱狀圖、迷你折線圖、進度條 |

---

## 🚀 快速開始

### 環境要求

- **Python 3.8+**（無需安裝任何外部套件）
- **Git**（命令列工具）

### 安裝

```bash
# 複製倉庫
git clone https://github.com/gitstq/RepoLens-Pro.git
cd RepoLens-Pro

# 就這麼簡單！無需 pip install。
```

### 使用方法

```bash
# 執行完整儀表盤（分析當前目錄）
python -m repolens dashboard

# 分析指定倉庫
python -m repolens dashboard --repo /path/to/your/repo

# 貢獻者分析
python -m repolens contributors --repo /path/to/your/repo

# 程式碼統計
python -m repolens stats --repo /path/to/your/repo

# 分支分析
python -m repolens branches --repo /path/to/your/repo

# 匯出 JSON 報告
python -m repolens export --format json --output report.json

# 匯出 Markdown 報告
python -m repolens export --format markdown --output report.md

# 按時間範圍過濾
python -m repolens dashboard --since "2024-01-01" --until "2024-12-31"

# 按作者過濾
python -m repolens contributors --author "username"

# 停用顏色（適用於管道輸出/CI環境）
python -m repolens dashboard --no-color
```

---

## 📖 詳細使用指南

### 儀表盤模式

儀表盤是預設檢視，提供全面的倉庫概覽：

```bash
python -m repolens dashboard
```

展示內容包括：
- **倉庫概覽**：總提交數、貢獻者數、分支數、活躍天數
- **貢獻者排行**：按提交數排名，配有視覺化柱狀圖
- **語言分佈**：按程式語言的程式碼量分佈
- **提交活躍度**：按小時和星期的提交分佈模式
- **分支健康度**：活躍分支與過期分支概覽
- **最近動態**：最新提交記錄（含作者和提交資訊）

### 進階用法

```bash
# 僅分析最近30天
python -m repolens dashboard --since "$(date -d '30 days ago' +%Y-%m-%d)"

# 組合過濾條件
python -m repolens stats --repo ./my-project --since "2024-06-01" --author "john"

# 匯出報告到指定檔案
python -m repolens export --format json --output my-repo-analysis.json

# 查看所有選項說明
python -m repolens --help
python -m repolens dashboard --help
```

### 輸出示例

**貢獻者表格：**
```
┌──────────────────┬──────────┬────────────┬────────────┐
│ 貢獻者           │ 提交數   │ 程式碼行 +/- │ 活躍天數  │
├──────────────────┼──────────┼────────────┼────────────┤
│ alice            │      142 │ +12,450/-3 │         89 │
│ bob              │       87 │ +8,200/-1  │         52 │
│ charlie          │       45 │ +3,100/-89 │         31 │
└──────────────────┴──────────┴────────────┴────────────┘
```

**提交熱力圖：**
```
週一 ░░▒▒▓▓████
週二 ░░▒▒▓███░
週三 ░▒▒▓▓████░
週四 ░░▒▓▓███░░
週五 ░░▒▒▓▓██░░
週六 ░░░▒▒▓░░░░
週日 ░░░▒░░░░░░
```

---

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴哲學**：開發者工具應該是零摩擦的。不需要 `pip install`，不需要 `npm install`，不需要 Docker。只需要 Python 和 Git。
2. **終端原生**：終端是開發者的主戰場。我們的 UI 為終端美學而生——簡潔、多彩、資訊密集。
3. **可組合架構**：每個模組（分析器、UI、貢獻者、統計、報告）都是獨立的，可以單獨使用。
4. **效能優先**：透過 subprocess 高效呼叫 Git 命令，最小化開銷。

### 技術選型

- **開發語言**：Python 3.8+（僅標準庫）
- **Git 整合**：基於 subprocess 的 Git 命令執行
- **終端 UI**：ANSI 跳脫碼實現顏色、游標控制和文字格式化
- **資料處理**：collections、datetime、re、json——全部來自標準庫

### 迭代規劃

- [ ] **v1.1**：支援遠端倉庫分析（無需本地克隆即可分析）
- [ ] **v1.2**：GitLab / Gitea 平台整合支援
- [ ] **v1.3**：Web 版 HTML 報告生成
- [ ] **v2.0**：互動式 TUI 模式，支援鍵盤導航（基於 curses）
- [ ] **v2.1**：外掛系統，支援自訂分析器
- [ ] **v2.2**：CI/CD 整合徽章和指標

---

## 📦 安裝與部署

### 作為獨立工具使用

```bash
git clone https://github.com/gitstq/RepoLens-Pro.git
cd RepoLens-Pro
python -m repolens dashboard
```

### 作為 Python 套件安裝

```bash
cd RepoLens-Pro
pip install -e .

# 現在可以作為命令直接使用
repolens dashboard
repolens contributors --repo /path/to/repo
```

### 相容環境

| 平台 | 支援狀態 |
|---|---|
| Linux (x86_64, ARM64) | ✅ 完全支援 |
| macOS (Intel, Apple Silicon) | ✅ 完全支援 |
| Windows (PowerShell, CMD) | ✅ 完全支援 |
| CI/CD (GitHub Actions, GitLab CI) | ✅ 支援（使用 `--no-color`） |

---

## 🤝 貢獻指南

歡迎貢獻程式碼！請遵循以下規範：

1. **Fork** 本倉庫
2. **建立** 功能分支：`git checkout -b feat/my-feature`
3. **編寫** 程式碼，確保包含型別註解和文件字串
4. **測試** 你的修改：`python -m pytest tests/`
5. **提交** 並使用規範的提交資訊：`feat: 新增分析器`
6. **推送** 並建立 Pull Request

### 問題回報

- 使用 [GitHub Issues](https://github.com/gitstq/RepoLens-Pro/issues) 提交 Bug 回報和功能建議
- 請附上你的 Python 版本、作業系統和導致問題的命令
- 如有可能，請附上終端輸出截圖

---

## 📄 開源協議

本專案基於 **MIT 協議** 開源——詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  由 <a href="https://github.com/gitstq">gitstq</a> 用 ❤️ 打造
  <br>
  ⭐ 如果你覺得 RepoLens Pro 有用，請給它一個 Star！
</p>
