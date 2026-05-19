"""
代码统计模块 / Code Statistics Module

提供按文件类型、按目录的代码行数统计，代码变更趋势分析，
文件大小分布和仓库增长曲线数据。

Provides code line statistics by file type and directory, code change
trend analysis, file size distribution, and repository growth curve data.
"""

import os
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from .analyzer import FileStats, GitAnalyzer, LanguageStats
from .ui import (
    Colors,
    render_bar_chart,
    render_key_value,
    render_progress_bar,
    render_section_header,
    style,
)
from .utils import (
    format_number,
    format_percentage,
    get_file_extension,
    map_extension_to_language,
    run_git_command,
    safe_divide,
    truncate_string,
)


@dataclass
class DirectoryStats:
    """目录统计数据类 / Directory statistics data class."""
    path: str = ""
    files: int = 0
    total_lines: int = 0
    total_insertions: int = 0
    total_deletions: int = 0
    subdirectories: Dict[str, "DirectoryStats"] = field(default_factory=dict)


@dataclass
class CodeTrend:
    """代码趋势数据类 / Code trend data class."""
    period: str = ""
    commits: int = 0
    insertions: int = 0
    deletions: int = 0
    net_lines: int = 0
    files_changed: int = 0


class CodeStatsAnalyzer:
    """
    代码统计分析器 / Code Statistics Analyzer

    提供多维度代码统计和分析能力。
    Provides multi-dimensional code statistics and analysis capabilities.

    Args:
        analyzer: Git分析器实例 / Git analyzer instance
    """

    def __init__(self, analyzer: GitAnalyzer) -> None:
        """
        初始化代码统计分析器。
        Initialize the code statistics analyzer.

        Args:
            analyzer: 已初始化的Git分析器 / An initialized Git analyzer
        """
        self.analyzer = analyzer

    def get_language_breakdown(self) -> Dict[str, LanguageStats]:
        """
        获取编程语言分布。
        Get programming language distribution.

        Returns:
            语言名称到语言统计的映射 / Language name to LanguageStats mapping
        """
        return self.analyzer.get_language_stats()

    def get_directory_stats(self, max_depth: int = 3) -> DirectoryStats:
        """
        获取按目录的代码统计。
        Get code statistics by directory.

        Args:
            max_depth: 最大目录深度 / Maximum directory depth

        Returns:
            目录统计树 / Directory statistics tree
        """
        file_stats = self.analyzer.get_file_stats()
        root = DirectoryStats(path=".")

        for filepath, fs in file_stats.items():
            parts = filepath.replace("\\", "/").split("/")
            current = root

            for i, part in enumerate(parts[:-1]):
                if i >= max_depth:
                    break
                if part not in current.subdirectories:
                    current.subdirectories[part] = DirectoryStats(path=part)
                current = current.subdirectories[part]

            current.files += 1
            current.total_lines += fs.current_lines
            current.total_insertions += fs.total_insertions
            current.total_deletions += fs.total_deletions

        return root

    def get_file_size_distribution(self) -> Dict[str, int]:
        """
        获取文件大小分布。
        Get file size distribution.

        Returns:
            大小范围到文件数的映射 / Size range to file count mapping
        """
        file_stats = self.analyzer.get_file_stats()
        distribution: Dict[str, int] = defaultdict(int)

        size_ranges = [
            ("微型/Micro (<50行)", 0, 50),
            ("小型/Small (50-200行)", 50, 200),
            ("中型/Medium (200-500行)", 200, 500),
            ("大型/Large (500-1000行)", 500, 1000),
            ("超大型/Huge (>1000行)", 1000, float("inf")),
        ]

        for fs in file_stats.values():
            for label, low, high in size_ranges:
                if low <= fs.current_lines < high:
                    distribution[label] += 1
                    break

        return dict(distribution)

    def get_code_change_trend(
        self, period: str = "monthly"
    ) -> List[CodeTrend]:
        """
        获取代码变更趋势。
        Get code change trend.

        Args:
            period: 统计周期 ("monthly" 或 "weekly")
                    Statistics period ("monthly" or "weekly")

        Returns:
            代码趋势列表 / List of code trends
        """
        commits = self.analyzer.get_commits()
        period_data: Dict[str, CodeTrend] = {}

        for commit in commits:
            if not commit.date:
                continue

            if period == "weekly":
                # ISO周格式
                key = commit.date.strftime("%Y-W%W")
            else:
                key = commit.date.strftime("%Y-%m")

            if key not in period_data:
                period_data[key] = CodeTrend(period=key)

            trend = period_data[key]
            trend.commits += 1
            trend.insertions += commit.insertions
            trend.deletions += commit.deletions
            trend.net_lines += commit.insertions - commit.deletions
            trend.files_changed += commit.files_changed

        return sorted(period_data.values(), key=lambda t: t.period)

    def get_top_changed_files(self, top_n: int = 20) -> List[Tuple[str, int]]:
        """
        获取变更最频繁的文件。
        Get the most frequently changed files.

        Args:
            top_n: 返回前N个 / Return top N

        Returns:
            List[Tuple[文件路径, 变更次数]] / List of (filepath, change count)
        """
        return self.analyzer.get_file_change_frequency(top_n)

    def get_repo_growth_data(self) -> List[Tuple[str, int]]:
        """
        获取仓库增长曲线数据。
        Get repository growth curve data.

        Returns:
            List[Tuple[月份, 累计行数]] / List of (month, cumulative lines)
        """
        trends = self.get_code_change_trend("monthly")
        cumulative = 0
        growth_data = []

        for trend in trends:
            cumulative += trend.net_lines
            growth_data.append((trend.period, max(cumulative, 0)))

        return growth_data

    def render_language_stats(self) -> str:
        """
        渲染语言统计信息。
        Render language statistics.

        Returns:
            渲染后的语言统计 / Rendered language stats
        """
        lang_stats = self.get_language_breakdown()
        if not lang_stats:
            return style("  暂无语言统计数据 / No language data", Colors.DIM)

        result = [render_section_header("语言分布 / Language Distribution")]

        total_lines = sum(ls.lines for ls in lang_stats.values())
        total_files = sum(ls.files for ls in lang_stats.values())

        # 语言柱状图
        lang_data = {ls.language: ls.lines for ls in lang_stats.values()}
        result.append(render_bar_chart(lang_data, max_width=40))

        # 详细表格
        rows = []
        for ls in lang_stats.values():
            rows.append([
                ls.language,
                str(ls.files),
                format_number(ls.lines),
                format_percentage(ls.percentage),
                f"+{format_number(ls.insertions)}",
                f"-{format_number(ls.deletions)}",
            ])

        from .ui import render_table
        result.append(
            render_table(
                ["语言/Lang", "文件/Files", "行数/Lines", "占比/Pct", "新增/Add", "删除/Del"],
                rows,
            )
        )

        # 汇总
        result.append(f"\n  {style('总计/Total:', Colors.BOLD)} "
                      f"{format_number(total_files)} 文件, "
                      f"{format_number(total_lines)} 行")

        return "\n".join(result)

    def render_directory_tree(self, max_depth: int = 3) -> str:
        """
        渲染目录代码统计树。
        Render directory code statistics tree.

        Args:
            max_depth: 最大深度 / Maximum depth

        Returns:
            渲染后的目录树 / Rendered directory tree
        """
        dir_stats = self.get_directory_stats(max_depth)

        result = [render_section_header("目录结构 / Directory Structure")]

        def _render_node(
            node: DirectoryStats, prefix: str = "", depth: int = 0
        ) -> List[str]:
            """递归渲染目录节点。/ Recursively render directory nodes."""
            lines = []
            icon = style("📁", Colors.BRIGHT_YELLOW) if depth > 0 else style("📁", Colors.BRIGHT_CYAN)
            name = style(node.path, Colors.BOLD)
            info = style(
                f" ({node.files} 文件, {format_number(node.total_lines)} 行)",
                Colors.DIM,
            )
            lines.append(f"{prefix}{icon} {name}{info}")

            sorted_subs = sorted(
                node.subdirectories.items(),
                key=lambda x: x[1].total_lines,
                reverse=True,
            )

            for i, (sub_name, sub_node) in enumerate(sorted_subs[:10]):
                is_last = i == len(sorted_subs[:10]) - 1
                connector = style("└── ", Colors.DIM) if is_last else style("├── ", Colors.DIM)
                new_prefix = prefix + (style("    ", Colors.DIM) if is_last else style("│   ", Colors.DIM))
                sub_lines = _render_node(sub_node, new_prefix, depth + 1)
                if sub_lines:
                    lines.append(f"{prefix}{connector}{sub_lines[0].lstrip(prefix)}")
                    lines.extend(sub_lines[1:])

            return lines

        tree_lines = _render_node(dir_stats)
        result.extend(tree_lines)

        return "\n".join(result)

    def render_change_trend(self, period: str = "monthly") -> str:
        """
        渲染代码变更趋势。
        Render code change trend.

        Args:
            period: 统计周期 / Statistics period

        Returns:
            渲染后的趋势图 / Rendered trend chart
        """
        trends = self.get_code_change_trend(period)
        if not trends:
            return style("  暂无趋势数据 / No trend data", Colors.DIM)

        period_label = "月度/Monthly" if period == "monthly" else "周度/Weekly"
        result = [render_section_header(f"代码变更趋势 / Code Change Trend ({period_label})")]

        # 净增行数柱状图
        net_data = {t.period: t.net_lines for t in trends}
        result.append(render_bar_chart(net_data, max_width=40))

        # 详细数据
        rows = []
        for t in trends:
                net_str = f"+{format_number(t.net_lines)}" if t.net_lines >= 0 else f"-{format_number(abs(t.net_lines))}"
                rows.append([
                    t.period,
                    str(t.commits),
                    f"+{format_number(t.insertions)}",
                    f"-{format_number(t.deletions)}",
                    net_str,
                    str(t.files_changed),
                ])

        from .ui import render_table
        result.append(
            render_table(
                ["周期/Period", "提交/Commits", "新增/Add", "删除/Del", "净增/Net", "文件/Files"],
                rows,
            )
        )

        return "\n".join(result)

    def render_file_size_stats(self) -> str:
        """
        渲染文件大小分布统计。
        Render file size distribution statistics.

        Returns:
            渲染后的统计 / Rendered statistics
        """
        distribution = self.get_file_size_distribution()
        if not distribution:
            return style("  暂无文件大小数据 / No file size data", Colors.DIM)

        result = [render_section_header("文件大小分布 / File Size Distribution")]

        total_files = sum(distribution.values())
        for label, count in distribution.items():
            pct = safe_divide(count, total_files) * 100
            bar = render_progress_bar(count, total_files, width=20)
            result.append(f"  {label}")
            result.append(f"    {bar} {style(f'{count} 文件 ({format_percentage(pct)})', Colors.DIM)}")

        return "\n".join(result)

    def render_top_files(self, top_n: int = 15) -> str:
        """
        渲染变更最频繁的文件。
        Render the most frequently changed files.

        Args:
            top_n: 显示前N个 / Show top N

        Returns:
            渲染后的文件列表 / Rendered file list
        """
        top_files = self.get_top_changed_files(top_n)
        if not top_files:
            return style("  暂无文件变更数据 / No file change data", Colors.DIM)

        result = [render_section_header(f"高频变更文件 / Most Changed Files (Top {top_n})")]

        max_changes = top_files[0][1] if top_files else 1
        for filepath, changes in top_files:
            ratio = safe_divide(changes, max_changes)
            bar_width = int(ratio * 30)
            bar = style("█" * bar_width, Colors.BRIGHT_CYAN)
            path_str = style(truncate_string(filepath, 45), Colors.WHITE)
            changes_str = style(f"{changes:>4} 次", Colors.BRIGHT_YELLOW)
            result.append(f"  {path_str} {bar} {changes_str}")

        return "\n".join(result)
