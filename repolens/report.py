"""
报告生成模块 / Report Generation Module

支持终端仪表盘实时渲染、JSON格式导出和Markdown格式导出。
Supports terminal dashboard real-time rendering, JSON export, and Markdown export.
"""

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from .analyzer import BranchInfo, GitAnalyzer
from .contributors import ContributorAnalyzer
from .stats import CodeStatsAnalyzer
from .ui import (
    Colors,
    render_bar_chart,
    render_dashboard,
    render_heatmap,
    render_key_value,
    render_progress_bar,
    render_section_header,
    render_table,
    render_title,
    style,
)
from .utils import (
    calculate_relative_time,
    format_number,
    format_percentage,
    get_repo_name,
    get_repo_remote_url,
    safe_divide,
    truncate_string,
)


class ReportGenerator:
    """
    报告生成器 / Report Generator

    生成多格式的Git仓库分析报告。
    Generates Git repository analysis reports in multiple formats.

    Args:
        analyzer: Git分析器实例 / Git analyzer instance
    """

    def __init__(self, analyzer: GitAnalyzer) -> None:
        """
        初始化报告生成器。
        Initialize the report generator.

        Args:
            analyzer: 已初始化的Git分析器 / An initialized Git analyzer
        """
        self.analyzer = analyzer
        self.contributor_analyzer = ContributorAnalyzer(analyzer)
        self.stats_analyzer = CodeStatsAnalyzer(analyzer)

    def generate_dashboard(self) -> str:
        """
        生成完整的终端仪表盘报告。
        Generate a complete terminal dashboard report.

        Returns:
            仪表盘字符串 / Dashboard string
        """
        repo_name = get_repo_name(self.analyzer.repo_path)
        sections = []

        # 标题
        sections.append(render_title(f"RepoLens - {repo_name}"))

        # 仓库概览
        sections.append(self._render_repo_overview())

        # 贡献者概览
        sections.append(self.contributor_analyzer.render_contributor_overview())

        # 提交时间分布
        sections.append(self._render_commit_time_analysis())

        # 语言分布
        sections.append(self.stats_analyzer.render_language_stats())

        # 分支分析
        sections.append(self._render_branch_analysis())

        # 代码变更趋势
        sections.append(self.stats_analyzer.render_change_trend())

        # 高频变更文件
        sections.append(self.stats_analyzer.render_top_files(10))

        return render_dashboard(sections)

    def _render_repo_overview(self) -> str:
        """
        渲染仓库概览。
        Render repository overview.

        Returns:
            概览字符串 / Overview string
        """
        total_commits = self.analyzer.get_total_commits()
        contributors = self.analyzer.get_contributors()
        branches = self.analyzer.get_branches()
        remote_url = get_repo_remote_url(self.analyzer.repo_path)

        # 最近提交
        commits = self.analyzer.get_commits(limit=1)
        last_commit_date = commits[0].date if commits else None
        last_commit_msg = commits[0].message if commits else "N/A"

        overview = {
            "仓库/Repo": get_repo_name(self.analyzer.repo_path),
            "路径/Path": self.analyzer.repo_path,
            "远程/Remote": remote_url or "未设置/Not set",
            "总提交/Commits": format_number(total_commits),
            "贡献者/Contributors": str(len(contributors)),
            "分支/Branches": str(len([b for b in branches if not b.is_remote])),
            "远程分支/Remotes": str(len([b for b in branches if b.is_remote])),
        }

        if last_commit_date:
            overview["最近提交/Last commit"] = calculate_relative_time(last_commit_date)

        result = render_key_value(overview, "仓库概览 / Repository Overview")

        # 最近提交信息
        if commits:
            result += f"\n  {style('最近提交 / Latest:', Colors.DIM)} " \
                      f"{style(commits[0].short_hash, Colors.BRIGHT_YELLOW)} " \
                      f"{style(truncate_string(last_commit_msg, 60), Colors.WHITE)}"

        return result

    def _render_commit_time_analysis(self) -> str:
        """
        渲染提交时间分析。
        Render commit time analysis.

        Returns:
            时间分析字符串 / Time analysis string
        """
        hourly = self.analyzer.get_hourly_distribution()
        weekday = self.analyzer.get_weekday_distribution()

        result = render_section_header("提交时间分析 / Commit Time Analysis")

        # 按小时分布
        if hourly:
            hour_data = {f"{h:02d}:00": v for h, v in hourly.items()}
            result += "\n" + render_bar_chart(
                hour_data, title="按小时 / By Hour", max_width=35
            )

        # 按星期分布
        if weekday:
            result += "\n" + render_bar_chart(
                weekday, title="按星期 / By Weekday", max_width=35
            )

        return result

    def _render_branch_analysis(self) -> str:
        """
        渲染分支分析。
        Render branch analysis.

        Returns:
            分支分析字符串 / Branch analysis string
        """
        branches = self.analyzer.get_branches()
        if not branches:
            return style("  暂无分支数据 / No branch data", Colors.DIM)

        result = render_section_header("分支分析 / Branch Analysis")

        local_branches = [b for b in branches if not b.is_remote]
        remote_branches = [b for b in branches if b.is_remote]

        # 本地分支
        if local_branches:
            result += f"\n  {style('本地分支 / Local:', Colors.BOLD)}"
            for branch in local_branches:
                current = style(" *", Colors.BRIGHT_GREEN) if branch.is_current else "  "
                name = style(branch.name, Colors.BRIGHT_CYAN if branch.is_current else Colors.WHITE)
                commits_str = style(f"{branch.commit_count} 提交", Colors.DIM)

                if branch.last_commit_date:
                    time_str = style(
                        calculate_relative_time(branch.last_commit_date),
                        Colors.DIM,
                    )
                else:
                    time_str = style("N/A", Colors.DIM)

                result += f"\n{current} {name}  {commits_str}  {time_str}"

        # 远程分支
        if remote_branches:
            result += f"\n\n  {style(f'远程分支 / Remote ({len(remote_branches)}):', Colors.BOLD)}"
            for branch in remote_branches[:10]:
                name = style(branch.name, Colors.DIM)
                result += f"\n    {name}"

            if len(remote_branches) > 10:
                result += f"\n    {style(f'... 还有 {len(remote_branches) - 10} 个远程分支', Colors.DIM)}"

        return result

    def export_json(self, output_path: Optional[str] = None) -> str:
        """
        导出JSON格式报告。
        Export report in JSON format.

        Args:
            output_path: 输出文件路径，None则返回字符串
                        Output file path, None to return string

        Returns:
            JSON字符串或空字符串（写入文件时）/ JSON string or empty (when writing to file)
        """
        report_data: Dict[str, Any] = {
            "repository": {
                "name": get_repo_name(self.analyzer.repo_path),
                "path": self.analyzer.repo_path,
                "remote_url": get_repo_remote_url(self.analyzer.repo_path),
                "generated_at": datetime.now().isoformat(),
            },
            "summary": {
                "total_commits": self.analyzer.get_total_commits(),
                "contributors_count": len(self.analyzer.get_contributors()),
                "branches_count": len(self.analyzer.get_branches()),
            },
            "contributors": [],
            "languages": {},
            "commit_frequency": self.analyzer.get_commit_frequency(),
            "hourly_distribution": {
                str(k): v for k, v in self.analyzer.get_hourly_distribution().items()
            },
            "weekday_distribution": self.analyzer.get_weekday_distribution(),
            "branches": [],
        }

        # 贡献者数据
        for c in self.analyzer.get_contributors():
            report_data["contributors"].append({
                "name": c.name,
                "email": c.email,
                "commits": c.commits,
                "insertions": c.insertions,
                "deletions": c.deletions,
                "files_changed": c.files_changed,
                "first_commit": c.first_commit.isoformat() if c.first_commit else None,
                "last_commit": c.last_commit.isoformat() if c.last_commit else None,
            })

        # 语言数据
        for lang, stats in self.analyzer.get_language_stats().items():
            report_data["languages"][lang] = {
                "files": stats.files,
                "lines": stats.lines,
                "percentage": round(stats.percentage, 2),
            }

        # 分支数据
        for b in self.analyzer.get_branches():
            report_data["branches"].append({
                "name": b.name,
                "is_current": b.is_current,
                "is_remote": b.is_remote,
                "last_commit_date": b.last_commit_date.isoformat() if b.last_commit_date else None,
                "commit_count": b.commit_count,
            })

        json_str = json.dumps(report_data, indent=2, ensure_ascii=False)

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(json_str)
            return ""

        return json_str

    def export_markdown(self, output_path: Optional[str] = None) -> str:
        """
        导出Markdown格式报告。
        Export report in Markdown format.

        Args:
            output_path: 输出文件路径，None则返回字符串
                        Output file path, None to return string

        Returns:
            Markdown字符串或空字符串（写入文件时）
            Markdown string or empty (when writing to file)
        """
        lines: List[str] = []
        repo_name = get_repo_name(self.analyzer.repo_path)
        total_commits = self.analyzer.get_total_commits()
        contributors = self.analyzer.get_contributors()
        branches = self.analyzer.get_branches()

        lines.append(f"# RepoLens - {repo_name}")
        lines.append(f"\n> 生成时间 / Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # 概览
        lines.append("## 仓库概览 / Repository Overview")
        lines.append("")
        lines.append(f"| 指标 / Metric | 值 / Value |")
        lines.append(f"|---|---|")
        lines.append(f"| 总提交 / Total Commits | {total_commits} |")
        lines.append(f"| 贡献者 / Contributors | {len(contributors)} |")
        lines.append(f"| 分支 / Branches | {len([b for b in branches if not b.is_remote])} |")
        remote_url = get_repo_remote_url(self.analyzer.repo_path)
        if remote_url:
            lines.append(f"| 远程 / Remote | `{remote_url}` |")
        lines.append("")

        # 贡献者
        lines.append("## 贡献者 / Contributors")
        lines.append("")
        lines.append("| 排名 / Rank | 名称 / Name | 提交 / Commits | 新增 / Additions | 删除 / Deletions |")
        lines.append("|---|---|---|---|---|")
        for i, c in enumerate(contributors):
            lines.append(
                f"| #{i + 1} | {c.name} | {c.commits} | +{c.insertions} | -{c.deletions} |"
            )
        lines.append("")

        # 语言分布
        lang_stats = self.analyzer.get_language_stats()
        if lang_stats:
            lines.append("## 语言分布 / Language Distribution")
            lines.append("")
            lines.append("| 语言 / Language | 文件 / Files | 行数 / Lines | 占比 / Percentage |")
            lines.append("|---|---|---|---|")
            for lang, stats in lang_stats.items():
                lines.append(
                    f"| {lang} | {stats.files} | {stats.lines} | {stats.percentage:.1f}% |"
                )
            lines.append("")

        # 提交时间分布
        hourly = self.analyzer.get_hourly_distribution()
        if hourly:
            lines.append("## 提交时间分布 / Commit Time Distribution")
            lines.append("")
            lines.append("### 按小时 / By Hour")
            lines.append("")
            lines.append("| 小时 / Hour | 提交数 / Commits |")
            lines.append("|---|---|")
            for hour, count in hourly.items():
                bar = "█" * (count // max(hourly.values()) * 20) if max(hourly.values()) > 0 else ""
                lines.append(f"| {hour:02d}:00 | {count} {bar} |")
            lines.append("")

        # 分支
        local_branches = [b for b in branches if not b.is_remote]
        if local_branches:
            lines.append("## 分支 / Branches")
            lines.append("")
            lines.append("| 分支 / Branch | 提交数 / Commits | 当前 / Current | 最近活跃 / Last Active |")
            lines.append("|---|---|---|---|")
            for b in local_branches:
                current = "Yes" if b.is_current else "No"
                last_active = b.last_commit_date.strftime("%Y-%m-%d") if b.last_commit_date else "N/A"
                lines.append(f"| `{b.name}` | {b.commit_count} | {current} | {last_active} |")
            lines.append("")

        md_str = "\n".join(lines)

        if output_path:
            os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(md_str)
            return ""

        return md_str
