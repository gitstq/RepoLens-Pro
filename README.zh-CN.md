# 🔍 RepoLens Pro

**AI驱动的Git仓库智能分析仪表盘**

🇺🇸 English | 🇭🇰 [繁體中文](README.zh-TW.md) | 🇨🇳 简体中文

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Tests-67%20Passed-brightgreen.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="Version">
</p>

---

## 🎉 项目介绍

RepoLens Pro 是一款**轻量级、零依赖**的终端Git仓库智能分析仪表盘。它能将原始的Git数据转化为美观、直观、可操作的分析洞察——一切都在你的终端中完成。

**为什么选择 RepoLens Pro？**

- 🚫 **厌倦了臃肿的工具？** 不需要 Node.js、Docker 或复杂的配置，只需 Python 3.8+ 和 Git。
- 📊 **想一眼看透仓库全貌？** 仪表盘提供贡献者画像、代码统计、分支健康度、提交模式——一屏尽览。
- 🔍 **需要导出报告？** 一条命令即可生成 JSON 或 Markdown 格式的分析报告。
- 🎨 **追求终端美学？** ANSI 驱动的表格、柱状图、热力图和迷你折线图，让数据栩栩如生。

**灵感来源**：GitHub Trending 上 AI 驱动的开发者效率工具持续升温，RepoLens Pro 聚焦于最核心的需求——**快速、清晰、美观的仓库洞察**，零负担上手。

---

## ✨ 核心特性

| 特性 | 描述 |
|---|---|
| 📊 **交互式仪表盘** | 全屏终端仪表盘，多面板分析视图 |
| 👥 **贡献者画像** | 活跃时段分析、专长领域、贡献趋势 |
| 📈 **代码统计** | 语言分布、目录分析、文件大小分布 |
| 🌿 **分支健康度** | 活跃/过期分支检测、合并状态概览 |
| 🔥 **提交热力图** | 可视化提交频率图（类似 GitHub 贡献图） |
| ⏰ **时间分析** | 按小时/星期/月份的提交分布模式 |
| 📋 **报告导出** | JSON 和 Markdown 格式报告生成 |
| 🚀 **零外部依赖** | 纯 Python 标准库——无需 pip install |
| 🎨 **富文本终端UI** | ANSI 彩色表格、柱状图、迷你折线图、进度条 |

---

## 🚀 快速开始

### 环境要求

- **Python 3.8+**（无需安装任何外部包）
- **Git**（命令行工具）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/RepoLens-Pro.git
cd RepoLens-Pro

# 就这么简单！无需 pip install。
```

### 使用方法

```bash
# 运行完整仪表盘（分析当前目录）
python -m repolens dashboard

# 分析指定仓库
python -m repolens dashboard --repo /path/to/your/repo

# 贡献者分析
python -m repolens contributors --repo /path/to/your/repo

# 代码统计
python -m repolens stats --repo /path/to/your/repo

# 分支分析
python -m repolens branches --repo /path/to/your/repo

# 导出 JSON 报告
python -m repolens export --format json --output report.json

# 导出 Markdown 报告
python -m repolens export --format markdown --output report.md

# 按时间范围过滤
python -m repolens dashboard --since "2024-01-01" --until "2024-12-31"

# 按作者过滤
python -m repolens contributors --author "username"

# 禁用颜色（适用于管道输出/CI环境）
python -m repolens dashboard --no-color
```

---

## 📖 详细使用指南

### 仪表盘模式

仪表盘是默认视图，提供全面的仓库概览：

```bash
python -m repolens dashboard
```

展示内容包括：
- **仓库概览**：总提交数、贡献者数、分支数、活跃天数
- **贡献者排行**：按提交数排名，配有可视化柱状图
- **语言分布**：按编程语言的代码量分布
- **提交活跃度**：按小时和星期的提交分布模式
- **分支健康度**：活跃分支与过期分支概览
- **最近动态**：最新提交记录（含作者和提交信息）

### 高级用法

```bash
# 仅分析最近30天
python -m repolens dashboard --since "$(date -d '30 days ago' +%Y-%m-%d)"

# 组合过滤条件
python -m repolens stats --repo ./my-project --since "2024-06-01" --author "john"

# 导出报告到指定文件
python -m repolens export --format json --output my-repo-analysis.json

# 查看所有选项帮助
python -m repolens --help
python -m repolens dashboard --help
```

### 输出示例

**贡献者表格：**
```
┌──────────────────┬──────────┬────────────┬────────────┐
│ 贡献者           │ 提交数   │ 代码行 +/- │ 活跃天数  │
├──────────────────┼──────────┼────────────┼────────────┤
│ alice            │      142 │ +12,450/-3 │         89 │
│ bob              │       87 │ +8,200/-1  │         52 │
│ charlie          │       45 │ +3,100/-89 │         31 │
└──────────────────┴──────────┴────────────┴────────────┘
```

**提交热力图：**
```
周一 ░░▒▒▓▓████
周二 ░░▒▒▓███░
周三 ░▒▒▓▓████░
周四 ░░▒▓▓███░░
周五 ░░▒▒▓▓██░░
周六 ░░░▒▒▓░░░░
周日 ░░░▒░░░░░░
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖哲学**：开发者工具应该是零摩擦的。不需要 `pip install`，不需要 `npm install`，不需要 Docker。只需要 Python 和 Git。
2. **终端原生**：终端是开发者的主战场。我们的 UI 为终端美学而生——简洁、多彩、信息密集。
3. **可组合架构**：每个模块（分析器、UI、贡献者、统计、报告）都是独立的，可以单独使用。
4. **性能优先**：通过 subprocess 高效调用 Git 命令，最小化开销。

### 技术选型

- **开发语言**：Python 3.8+（仅标准库）
- **Git 集成**：基于 subprocess 的 Git 命令执行
- **终端 UI**：ANSI 转义码实现颜色、光标控制和文本格式化
- **数据处理**：collections、datetime、re、json——全部来自标准库

### 迭代规划

- [ ] **v1.1**：支持远程仓库分析（无需本地克隆即可分析）
- [ ] **v1.2**：GitLab / Gitea 平台集成支持
- [ ] **v1.3**：Web 版 HTML 报告生成
- [ ] **v2.0**：交互式 TUI 模式，支持键盘导航（基于 curses）
- [ ] **v2.1**：插件系统，支持自定义分析器
- [ ] **v2.2**：CI/CD 集成徽章和指标

---

## 📦 安装与部署

### 作为独立工具使用

```bash
git clone https://github.com/gitstq/RepoLens-Pro.git
cd RepoLens-Pro
python -m repolens dashboard
```

### 作为 Python 包安装

```bash
cd RepoLens-Pro
pip install -e .

# 现在可以作为命令直接使用
repolens dashboard
repolens contributors --repo /path/to/repo
```

### 兼容环境

| 平台 | 支持状态 |
|---|---|
| Linux (x86_64, ARM64) | ✅ 完全支持 |
| macOS (Intel, Apple Silicon) | ✅ 完全支持 |
| Windows (PowerShell, CMD) | ✅ 完全支持 |
| CI/CD (GitHub Actions, GitLab CI) | ✅ 支持（使用 `--no-color`） |

---

## 🤝 贡献指南

欢迎贡献代码！请遵循以下规范：

1. **Fork** 本仓库
2. **创建** 功能分支：`git checkout -b feat/my-feature`
3. **编写** 代码，确保包含类型注解和文档字符串
4. **测试** 你的修改：`python -m pytest tests/`
5. **提交** 并使用规范的提交信息：`feat: 新增分析器`
6. **推送** 并创建 Pull Request

### 问题反馈

- 使用 [GitHub Issues](https://github.com/gitstq/RepoLens-Pro/issues) 提交 Bug 报告和功能建议
- 请附上你的 Python 版本、操作系统和导致问题的命令
- 如有可能，请附上终端输出截图

---

## 📄 开源协议

本项目基于 **MIT 协议** 开源——详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  由 <a href="https://github.com/gitstq">gitstq</a> 用 ❤️ 打造
  <br>
  ⭐ 如果你觉得 RepoLens Pro 有用，请给它一个 Star！
</p>
