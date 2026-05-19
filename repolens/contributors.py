"""
贡献者画像模块 / Contributor Profile Module

分析Git仓库中每个贡献者的详细画像，包括提交次数、代码行数、
活跃时间段、专长文件类型和贡献趋势。

Analyzes detailed profiles of each contributor in a Git repository,
including commit count, lines of code, active time periods,
specialized file types, and contribution trends.
"""

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from .analyzer import CommitInfo, ContributorStats, GitAnalyzer
from .ui import (
    Colors,
    render_bar_chart,
    render_key_value,
    render_progress_bar,
    render_section_header,
    style,
)
from .utils import format_number, format_percentage, safe_divide, truncate_string


@dataclass
class ContributorProfile:
    """贡献者画像数据类 / Contributor profile data class."""
    name: str = ""
    email: str = ""
    total_commits: int = 0
    total_insertions: int = 0
    total_deletions: int = 0
    total_files_changed: int = 0
    first_commit_date: Optional[datetime] = None
    last_commit_date: Optional[datetime] = None
    active_days: int = 0
    avg_commits_per_day: float = 0.0
    peak_hour: int = 0
    peak_weekday: str = ""
    top_file_types: List[Tuple[str, int]] = field(default_factory=list)
    monthly_trend: Dict[str, int] = field(default_factory=dict)
    hourly_distribution: Dict[int, int] = field(default_factory=dict)
    weekday_distribution: Dict[str, int] = field(default_factory=dict)


class ContributorAnalyzer:
    """
    贡献者分析器 / Contributor Analyzer

    深入分析每个贡献者的行为模式和贡献特征。
    Deeply analyzes each contributor's behavior patterns and contribution characteristics.

    Args:
        analyzer: Git分析器实例 / Git analyzer instance
    """

    def __init__(self, analyzer: GitAnalyzer) -> None:
        """
        初始化贡献者分析器。
        Initialize the contributor analyzer.

        Args:
            analyzer: 已初始化的Git分析器 / An initialized Git analyzer
        """
        self.analyzer = analyzer

    def get_contributor_profiles(self) -> List[ContributorProfile]:
        """
        获取所有贡献者的详细画像。
        Get detailed profiles for all contributors.

        Returns:
            贡献者画像列表 / List of contributor profiles
        """
        commits = self.analyzer.get_commits()
        contributor_data: Dict[str, ContributorProfile] = {}

        for commit in commits:
            key = commit.author_email
            if key not in contributor_data:
                contributor_data[key] = ContributorProfile(
                    name=commit.author,
                    email=commit.author_email,
                )

            profile = contributor_data[key]
            profile.total_commits += 1
            profile.total_insertions += commit.insertions
            profile.total_deletions += commit.deletions
            profile.total_files_changed += commit.files_changed

            if commit.date:
                if profile.first_commit_date is None or commit.date < profile.first_commit_date:
                    profile.first_commit_date = commit.date
                if profile.last_commit_date is None or commit.date > profile.last_commit_date:
                    profile.last_commit_date = commit.date

                # 按小时统计
                hour = commit.date.hour
                profile.hourly_distribution[hour] = profile.hourly_distribution.get(hour, 0) + 1

                # 按星期统计
                weekday_names = [
                    "周一/Mon", "周二/Tue", "周三/Wed", "周四/Thu",
                    "周五/Fri", "周六/Sat", "周日/Sun",
                ]
                wd = weekday_names[commit.date.weekday()]
                profile.weekday_distribution[wd] = profile.weekday_distribution.get(wd, 0) + 1

                # 按月统计
                month_key = commit.date.strftime("%Y-%m")
                profile.monthly_trend[month_key] = profile.monthly_trend.get(month_key, 0) + 1

        # 计算衍生指标
        for profile in contributor_data.values():
            # 活跃天数
            if profile.first_commit_date and profile.last_commit_date:
                delta = profile.last_commit_date - profile.first_commit_date
                profile.active_days = max(delta.days, 1)
                profile.avg_commits_per_day = safe_divide(
                    profile.total_commits, profile.active_days
                )

            # 高峰时段
            if profile.hourly_distribution:
                profile.peak_hour = max(
                    profile.hourly_distribution,
                    key=profile.hourly_distribution.get,
                )

            if profile.weekday_distribution:
                profile.peak_weekday = max(
                    profile.weekday_distribution,
                    key=profile.weekday_distribution.get,
                )

        return sorted(
            contributor_data.values(),
            key=lambda p: p.total_commits,
            reverse=True,
        )

    def get_contributor_file_types(
        self, contributor_email: str
    ) -> Dict[str, int]:
        """
        获取贡献者修改的文件类型分布。
        Get the file type distribution modified by a contributor.

        Args:
            contributor_email: 贡献者邮箱 / Contributor email

        Returns:
            文件扩展名到修改次数的映射 / Extension to modification count mapping
        """
        commits = self.analyzer.get_commits(author=contributor_email)
        file_types: Dict[str, int] = defaultdict(int)

        for commit in commits:
            # 获取每次提交修改的文件
            from .utils import run_git_command
            output, code = run_git_command(
                ["diff-tree", "--no-commit-id", "--name-only", "-r", commit.hash],
                self.analyzer.repo_path,
            )
            if code == 0 and output:
                for filepath in output.split("\n"):
                    if filepath.strip():
                        _, ext = filepath.rsplit(".", 1) if "." in filepath else ("", "")
                        file_types[ext.lower() if ext else "no-ext"] += 1

        return dict(sorted(file_types.items(), key=lambda x: x[1], reverse=True))

    def get_contributor_ranking(self) -> List[Tuple[str, int, int]]:
        """
        获取贡献者排名。
        Get contributor ranking.

        Returns:
            List[Tuple[名称, 提交数, 代码行数]] / List of (name, commits, lines)
        """
        profiles = self.get_contributor_profiles()
        return [
            (p.name, p.total_commits, p.total_insertions + p.total_deletions)
            for p in profiles
        ]

    def render_contributor_overview(self) -> str:
        """
        渲染贡献者概览。
        Render contributor overview.

        Returns:
            渲染后的概览字符串 / Rendered overview string
        """
        profiles = self.get_contributor_profiles()
        if not profiles:
            return style("  暂无贡献者数据 / No contributor data", Colors.DIM)

        result = [render_section_header("贡献者概览 / Contributor Overview")]

        total_commits = sum(p.total_commits for p in profiles)

        for i, profile in enumerate(profiles):
            rank_color = [
                Colors.BRIGHT_YELLOW, Colors.BRIGHT_CYAN, Colors.BRIGHT_GREEN,
            ][i] if i < 3 else Colors.WHITE

            rank = style(f"#{i + 1}", rank_color, Colors.BOLD)
            name = style(
                truncate_string(profile.name, 20), Colors.BOLD
            )
            commits_str = style(
                f"{format_number(profile.total_commits)} 次提交",
                Colors.BRIGHT_CYAN,
            )
            lines_str = style(
                f"+{format_number(profile.total_insertions)} / "
                f"-{format_number(profile.total_deletions)}",
                Colors.GREEN if profile.total_insertions >= profile.total_deletions else Colors.RED,
            )

            pct = safe_divide(profile.total_commits, total_commits) * 100
            pct_str = style(f"({format_percentage(pct)})", Colors.DIM)

            result.append(f"  {rank} {name}  {commits_str}  {lines_str}  {pct_str}")

        return "\n".join(result)

    def render_contributor_detail(
        self, contributor_name: Optional[str] = None
    ) -> str:
        """
        渲染贡献者详细画像。
        Render detailed contributor profile.

        Args:
            contributor_name: 贡献者名称，None则显示所有 / Contributor name, None for all

        Returns:
            渲染后的详细画像 / Rendered detailed profile
        """
        profiles = self.get_contributor_profiles()
        if not profiles:
            return style("  暂无贡献者数据 / No contributor data", Colors.DIM)

        if contributor_name:
            profiles = [p for p in profiles if contributor_name.lower() in p.name.lower()]
            if not profiles:
                return style(
                    f"  未找到贡献者 '{contributor_name}' / "
                    f"Contributor '{contributor_name}' not found",
                    Colors.RED,
                )

        result = []
        for profile in profiles[:5]:  # 最多显示5个
            name = style(profile.name, Colors.BRIGHT_CYAN, Colors.BOLD)
            result.append(f"\n  {'─' * 60}")
            result.append(f"  {name} ({profile.email})")
            result.append(f"  {'─' * 60}")

            # 基本信息
            info = {
                "提交/Commits": format_number(profile.total_commits),
                "新增/Insertions": f"+{format_number(profile.total_insertions)}",
                "删除/Deletions": f"-{format_number(profile.total_deletions)}",
                "文件/Files": format_number(profile.total_files_changed),
                "日均/Avg/day": f"{profile.avg_commits_per_day:.1f}",
                "高峰时段/Peak": f"{profile.peak_hour}:00" if profile.peak_hour else "N/A",
                "高峰日/Peak day": profile.peak_weekday or "N/A",
            }
            if profile.first_commit_date:
                info["首次提交/First"] = profile.first_commit_date.strftime("%Y-%m-%d")
            if profile.last_commit_date:
                info["最近提交/Last"] = profile.last_commit_date.strftime("%Y-%m-%d")

            result.append(render_key_value(info))

            # 活跃时间分布
            if profile.hourly_distribution:
                result.append(
                    render_bar_chart(
                        {f"{h:02d}:00": v for h, v in sorted(profile.hourly_distribution.items())},
                        title="活跃时段 / Active Hours",
                        max_width=30,
                    )
                )

        return "\n".join(result)

    def render_collaboration_matrix(self) -> str:
        """
        渲染协作矩阵（简要版）。
        Render a collaboration matrix (simplified version).

        Returns:
            协作矩阵字符串 / Collaboration matrix string
        """
        profiles = self.get_contributor_profiles()
        if len(profiles) < 2:
            return style(
                "  需要至少2位贡献者才能显示协作矩阵 / "
                "Need at least 2 contributors for collaboration matrix",
                Colors.DIM,
            )

        result = [render_section_header("协作概览 / Collaboration Overview")]

        total_commits = sum(p.total_commits for p in profiles)
        total_lines = sum(p.total_insertions + p.total_deletions for p in profiles)

        for profile in profiles:
            commit_pct = safe_divide(profile.total_commits, total_commits) * 100
            line_pct = safe_divide(
                profile.total_insertions + profile.total_deletions, total_lines
            ) * 100

            name = style(truncate_string(profile.name, 15), Colors.BRIGHT_CYAN)
            result.append(
                f"  {name}: "
                f"{style(f'{format_percentage(commit_pct)}', Colors.BRIGHT_GREEN)} 提交, "
                f"{style(f'{format_percentage(line_pct)}', Colors.BRIGHT_YELLOW)} 代码量"
            )

        return "\n".join(result)
