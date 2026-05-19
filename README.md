# 🔍 RepoLens Pro

**Intelligent Git Repository Analysis Dashboard with AI-Powered Insights**

[🇨🇳 简体中文](README.zh-CN.md) | [🇭🇰 繁體中文](README.zh-TW.md) | 🇺🇸 English

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Dependencies-Zero-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Tests-67%20Passed-brightgreen.svg" alt="Tests">
  <img src="https://img.shields.io/badge/Version-v1.0.0-orange.svg" alt="Version">
</p>

---

## 🎉 About RepoLens Pro

RepoLens Pro is a **lightweight, zero-dependency** terminal-based Git repository intelligence dashboard. It transforms raw Git data into beautiful, actionable insights — right in your terminal.

**Why RepoLens Pro?**

- 🚫 **Tired of bloated tools** that require Node.js, Docker, or complex setups? RepoLens Pro needs nothing but Python 3.8+ and Git.
- 📊 **Want to understand your repo at a glance?** The dashboard gives you contributor profiles, code statistics, branch health, and commit patterns — all in one view.
- 🔍 **Need to export reports?** Generate JSON or Markdown reports with a single command.
- 🎨 **Love beautiful terminal output?** ANSI-powered tables, bar charts, heatmaps, and sparklines make your data come alive.

**Inspired by** the growing demand for AI-driven developer productivity tools on GitHub Trending, RepoLens Pro focuses on what matters most: **fast, clear, and beautiful repository insights** without the overhead.

---

## ✨ Core Features

| Feature | Description |
|---|---|
| 📊 **Interactive Dashboard** | Full-screen terminal dashboard with multiple analysis panels |
| 👥 **Contributor Profiling** | Activity patterns, expertise analysis, contribution trends |
| 📈 **Code Statistics** | Language breakdown, directory analysis, file size distribution |
| 🌿 **Branch Health** | Active/stale branch detection, merge status overview |
| 🔥 **Commit Heatmap** | Visual commit frequency map (like GitHub's contribution graph) |
| ⏰ **Time Analysis** | Hourly/weekday/monthly commit distribution patterns |
| 📋 **Report Export** | JSON and Markdown report generation |
| 🚀 **Zero Dependencies** | Pure Python standard library — no pip install needed |
| 🎨 **Rich Terminal UI** | ANSI-colored tables, bar charts, sparklines, progress bars |

---

## 🚀 Quick Start

### Requirements

- **Python 3.8+** (no external packages needed)
- **Git** (command-line tool)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/RepoLens-Pro.git
cd RepoLens-Pro

# That's it! No pip install required.
```

### Usage

```bash
# Run the full dashboard (analyzes current directory)
python -m repolens dashboard

# Analyze a specific repository
python -m repolens dashboard --repo /path/to/your/repo

# Contributor analysis
python -m repolens contributors --repo /path/to/your/repo

# Code statistics
python -m repolens stats --repo /path/to/your/repo

# Branch analysis
python -m repolens branches --repo /path/to/your/repo

# Export report as JSON
python -m repolens export --format json --output report.json

# Export report as Markdown
python -m repolens export --format markdown --output report.md

# Filter by time range
python -m repolens dashboard --since "2024-01-01" --until "2024-12-31"

# Filter by author
python -m repolens contributors --author "username"

# Disable colors (for piping/CI)
python -m repolens dashboard --no-color
```

---

## 📖 Detailed Usage Guide

### Dashboard Mode

The dashboard is the default view and provides a comprehensive overview:

```bash
python -m repolens dashboard
```

This displays:
- **Repository Overview**: Total commits, contributors, branches, active days
- **Top Contributors**: Ranked by commits with visual bar chart
- **Language Distribution**: Code breakdown by programming language
- **Commit Activity**: Hourly and weekly distribution patterns
- **Branch Health**: Active vs. stale branches overview
- **Recent Activity**: Latest commits with author and message

### Advanced Options

```bash
# Analyze last 30 days only
python -m repolens dashboard --since "$(date -d '30 days ago' +%Y-%m-%d)"

# Combine filters
python -m repolens stats --repo ./my-project --since "2024-06-01" --author "john"

# Export to file with custom name
python -m repolens export --format json --output my-repo-analysis.json

# Show help for all options
python -m repolens --help
python -m repolens dashboard --help
```

### Output Examples

**Contributor Table:**
```
┌──────────────────┬──────────┬────────────┬────────────┐
│ Contributor      │ Commits  │ Lines +/-  │ Active Days│
├──────────────────┼──────────┼────────────┼────────────┤
│ alice            │      142 │ +12,450/-3 │         89 │
│ bob              │       87 │ +8,200/-1  │         52 │
│ charlie          │       45 │ +3,100/-89 │         31 │
└──────────────────┴──────────┴────────────┴────────────┘
```

**Commit Heatmap:**
```
Mon ░░▒▒▓▓████
Tue ░░▒▒▓███░
Wed ░▒▒▓▓████░
Thu ░░▒▓▓███░░
Fri ░░▒▒▓▓██░░
Sat ░░░▒▒▓░░░░
Sun ░░░▒░░░░░░
```

---

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero Dependency**: We believe developer tools should be frictionless. No `pip install`, no `npm install`, no Docker. Just Python and Git.
2. **Terminal-Native**: The terminal is where developers live. Our UI is designed for terminal aesthetics — clean, colorful, and information-dense.
3. **Composable Architecture**: Each module (analyzer, UI, contributors, stats, report) is independent and can be used standalone.
4. **Performance First**: Git data is parsed efficiently using subprocess calls with minimal overhead.

### Tech Stack

- **Language**: Python 3.8+ (standard library only)
- **Git Integration**: subprocess-based Git command execution
- **Terminal UI**: ANSI escape codes for colors, cursor movement, and text formatting
- **Data Processing**: collections, datetime, re, json — all from stdlib

### Roadmap

- [ ] **v1.1**: Remote repository analysis (clone & analyze without local checkout)
- [ ] **v1.2**: GitLab / Gitea integration support
- [ ] **v1.3**: Web-based HTML report generation
- [ ] **v2.0**: Interactive TUI mode with keyboard navigation (using curses)
- [ ] **v2.1**: Plugin system for custom analyzers
- [ ] **v2.2**: CI/CD integration badges and metrics

---

## 📦 Installation & Deployment

### As a Standalone Tool

```bash
git clone https://github.com/gitstq/RepoLens-Pro.git
cd RepoLens-Pro
python -m repolens dashboard
```

### As a Python Package

```bash
cd RepoLens-Pro
pip install -e .

# Now available as a command
repolens dashboard
repolens contributors --repo /path/to/repo
```

### Compatible Environments

| Platform | Status |
|---|---|
| Linux (x86_64, ARM64) | ✅ Fully supported |
| macOS (Intel, Apple Silicon) | ✅ Fully supported |
| Windows (PowerShell, CMD) | ✅ Fully supported |
| CI/CD (GitHub Actions, GitLab CI) | ✅ Supported (use `--no-color`) |

---

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. **Fork** the repository
2. **Create** a feature branch: `git checkout -b feat/my-feature`
3. **Write** code with proper type hints and docstrings
4. **Test** your changes: `python -m pytest tests/`
5. **Commit** with conventional messages: `feat: add new analyzer`
6. **Push** and open a Pull Request

### Issue Reporting

- Use [GitHub Issues](https://github.com/gitstq/RepoLens-Pro/issues) for bug reports and feature requests
- Include your Python version, OS, and the command that caused the issue
- Attach terminal output if possible

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
  <br>
  ⭐ If you find RepoLens Pro useful, please give it a star!
</p>
