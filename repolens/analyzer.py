"""
Git仓库分析引擎 / Git Repository Analysis Engine

负责解析Git仓库数据，提供提交历史、贡献者统计、分支分析、
文件变更频率、提交时间分布等多维度分析能力。

Responsible for parsing Git repository data, providing multi-dimensional
analysis capabilities including commit history, contributor statistics,
branch analysis, file change frequency, and commit time distribution.
"""

import os
import re
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Tuple

from .utils import (
    get_file_extension,
    map_extension_to_language,
    parse_date,
    run_git_command,
    safe_divide,
    validate_git_repo,
)


@dataclass
class CommitInfo:
    """提交信息数据类 / Commit information data class."""
    hash: str = ""
    short_hash: str = ""
    author: str = ""
    author_email: str = ""
    date: Optional[datetime] = None
    message: str = ""
    files_changed: int = 0
    insertions: int = 0
    deletions: int = 0


@dataclass
class ContributorStats:
    """贡献者统计数据类 / Contributor statistics data class."""
    name: str = ""
    email: str = ""
    commits: int = 0
    insertions: int = 0
    deletions: int = 0
    files_changed: int = 0
    first_commit: Optional[datetime] = None
    last_commit: Optional[datetime] = None
    active_hours: Dict[int, int] = field(default_factory=dict)
    active_weekdays: Dict[str, int] = field(default_factory=dict)
    file_types: Dict[str, int] = field(default_factory=dict)


@dataclass
class BranchInfo:
    """分支信息数据类 / Branch information data class."""
    name: str = ""
    is_current: bool = False
    is_remote: bool = False
    last_commit_date: Optional[datetime] = None
    last_commit_author: str = ""
    last_commit_message: str = ""
    ahead: int = 0
    behind: int = 0
    commit_count: int = 0


@dataclass
class FileStats:
    """文件统计数据类 / File statistics data class."""
    path: str = ""
    extension: str = ""
    language: str = ""
    current_lines: int = 0
    total_insertions: int = 0
    total_deletions: int = 0
    change_count: int = 0
    last_changed: Optional[datetime] = None


@dataclass
class LanguageStats:
    """语言统计数据类 / Language statistics data class."""
    language: str = ""
    extension: str = ""
    files: int = 0
    lines: int = 0
    insertions: int = 0
    deletions: int = 0
    percentage: float = 0.0


class GitAnalyzer:
    """
    Git仓库分析器 / Git Repository Analyzer

    通过调用Git命令行工具解析仓库数据，提供多维度分析能力。
    Parses repository data via Git CLI, providing multi-dimensional analysis.

    Args:
        repo_path: Git仓库路径 / Git repository path

    Raises:
        ValueError: 当路径不是有效的Git仓库时 / When path is not a valid Git repo
        FileNotFoundError: 当git命令不存在时 / When git command is not found
    """

    def __init__(self, repo_path: str = ".") -> None:
        """
        初始化Git分析器。
        Initialize the Git analyzer.

        Args:
            repo_path: Git仓库路径，默认为当前目录
                       Git repository path, defaults to current directory
        """
        self.repo_path = os.path.abspath(repo_path)
        if not validate_git_repo(self.repo_path):
            raise ValueError(
                f"'{self.repo_path}' 不是有效的Git仓库。/ "
                f"'{self.repo_path}' is not a valid Git repository."
            )
        self._commit_cache: Optional[List[CommitInfo]] = None

    def get_commits(
        self,
        since: Optional[str] = None,
        until: Optional[str] = None,
        author: Optional[str] = None,
        limit: int = 0,
    ) -> List[CommitInfo]:
        """
        获取提交历史。
        Get commit history.

        Args:
            since: 起始日期 / Start date
            until: 结束日期 / End date
            author: 作者筛选 / Author filter
            limit: 最大返回数量，0表示不限 / Max count, 0 for unlimited

        Returns:
            提交信息列表 / List of commit info
        """
        args = [
            "log",
            "--format=%H|%h|%an|%ae|%aI|%s",
            "--numstat",
        ]
        if since:
            args.extend(["--since", since])
        if until:
            args.extend(["--until", until])
        if author:
            args.extend(["--author", author])
        if limit > 0:
            args.extend(["-n", str(limit)])

        output, code = run_git_command(args, self.repo_path)
        if code != 0 or not output:
            return []

        commits = self._parse_log_output(output)
        return commits

    def _parse_log_output(self, output: str) -> List[CommitInfo]:
        """
        解析git log输出。
        Parse git log output.

        Args:
            output: git log原始输出 / Raw git log output

        Returns:
            解析后的提交列表 / Parsed commit list
        """
        commits: List[CommitInfo] = []
        current_commit: Optional[CommitInfo] = None
        insertions = 0
        deletions = 0
        files_changed = 0

        for line in output.split("\n"):
            if not line.strip():
                continue

            if "|" in line and line.count("|") >= 5:
                # 保存上一个commit
                if current_commit:
                    current_commit.insertions = insertions
                    current_commit.deletions = deletions
                    current_commit.files_changed = files_changed
                    commits.append(current_commit)

                parts = line.split("|", 5)
                current_commit = CommitInfo(
                    hash=parts[0],
                    short_hash=parts[1],
                    author=parts[2],
                    author_email=parts[3],
                    date=parse_date(parts[4]),
                    message=parts[5] if len(parts) > 5 else "",
                )
                insertions = 0
                deletions = 0
                files_changed = 0
            elif current_commit and "\t" in line:
                # numstat行: insertions\tdeletions\tfilename
                # 可能以\t开头（git log --numstat格式）
                parts = line.strip().split("\t")
                if len(parts) >= 3:
                    try:
                        ins = int(parts[0]) if parts[0] != "-" else 0
                        dels = int(parts[1]) if parts[1] != "-" else 0
                        insertions += ins
                        deletions += dels
                        files_changed += 1
                    except ValueError:
                        pass

        # 最后一个commit
        if current_commit:
            current_commit.insertions = insertions
            current_commit.deletions = deletions
            current_commit.files_changed = files_changed
            commits.append(current_commit)

        return commits

    def get_contributors(self) -> List[ContributorStats]:
        """
        获取贡献者统计信息。
        Get contributor statistics.

        Returns:
            贡献者统计列表 / List of contributor stats
        """
        commits = self.get_commits()
        contributor_map: Dict[str, ContributorStats] = {}

        for commit in commits:
            key = commit.author_email
            if key not in contributor_map:
                contributor_map[key] = ContributorStats(
                    name=commit.author,
                    email=commit.author_email,
                )

            stats = contributor_map[key]
            stats.commits += 1
            stats.insertions += commit.insertions
            stats.deletions += commit.deletions
            stats.files_changed += commit.files_changed

            if commit.date:
                if stats.first_commit is None or commit.date < stats.first_commit:
                    stats.first_commit = commit.date
                if stats.last_commit is None or commit.date > stats.last_commit:
                    stats.last_commit = commit.date

                # 活跃小时
                hour = commit.date.hour
                stats.active_hours[hour] = stats.active_hours.get(hour, 0) + 1

                # 活跃星期
                weekday_names = [
                    "周一/Mon", "周二/Tue", "周三/Wed", "周四/Thu",
                    "周五/Fri", "周六/Sat", "周日/Sun",
                ]
                weekday = weekday_names[commit.date.weekday()]
                stats.active_weekdays[weekday] = stats.active_weekdays.get(weekday, 0) + 1

        return sorted(contributor_map.values(), key=lambda c: c.commits, reverse=True)

    def get_branches(self) -> List[BranchInfo]:
        """
        获取分支信息。
        Get branch information.

        Returns:
            分支信息列表 / List of branch info
        """
        branches: List[BranchInfo] = []

        # 获取本地分支
        output, code = run_git_command(
            ["branch", "-v", "--no-abbrev"], self.repo_path
        )
        if code == 0 and output:
            current_branch_output, code2 = run_git_command(
                ["rev-parse", "--abbrev-ref", "HEAD"], self.repo_path
            )
            current_branch = current_branch_output if code2 == 0 else ""

            for line in output.split("\n"):
                line = line.strip()
                if not line:
                    continue
                is_current = line.startswith("*")
                line = line.lstrip("* ").strip()
                parts = line.split(None, 2)
                if len(parts) >= 2:
                    name = parts[0]
                    commit_hash = parts[1]
                    message = parts[2] if len(parts) > 2 else ""

                    # 获取最后提交日期
                    date_output, date_code = run_git_command(
                        ["log", "-1", "--format=%aI", commit_hash], self.repo_path
                    )
                    last_date = parse_date(date_output) if date_code == 0 else None

                    # 获取作者
                    author_output, author_code = run_git_command(
                        ["log", "-1", "--format=%an", commit_hash], self.repo_path
                    )
                    author = author_output if author_code == 0 else ""

                    # 获取提交数
                    count_output, count_code = run_git_command(
                        ["rev-list", "--count", commit_hash], self.repo_path
                    )
                    commit_count = int(count_output) if count_code == 0 else 0

                    branches.append(BranchInfo(
                        name=name,
                        is_current=(name == current_branch),
                        is_remote=False,
                        last_commit_date=last_date,
                        last_commit_author=author,
                        last_commit_message=message,
                        commit_count=commit_count,
                    ))

        # 获取远程分支
        remote_output, remote_code = run_git_command(
            ["branch", "-r", "-v", "--no-abbrev"], self.repo_path
        )
        if remote_code == 0 and remote_output:
            for line in remote_output.split("\n"):
                line = line.strip()
                if not line or "HEAD" in line:
                    continue
                parts = line.split(None, 2)
                if len(parts) >= 2:
                    name = parts[0]
                    commit_hash = parts[1]
                    message = parts[2] if len(parts) > 2 else ""

                    date_output, date_code = run_git_command(
                        ["log", "-1", "--format=%aI", commit_hash], self.repo_path
                    )
                    last_date = parse_date(date_output) if date_code == 0 else None

                    branches.append(BranchInfo(
                        name=name,
                        is_remote=True,
                        last_commit_date=last_date,
                        last_commit_message=message,
                    ))

        return branches

    def get_file_stats(self) -> Dict[str, FileStats]:
        """
        获取文件变更统计。
        Get file change statistics.

        Returns:
            文件路径到文件统计的映射 / File path to FileStats mapping
        """
        commits = self.get_commits()
        file_map: Dict[str, FileStats] = {}

        for commit in commits:
            # 获取每次提交的文件变更
            output, code = run_git_command(
                ["diff-tree", "--no-commit-id", "--numstat", "-r", commit.hash],
                self.repo_path,
            )
            if code != 0 or not output:
                continue

            for line in output.split("\n"):
                if not line.strip():
                    continue
                parts = line.split("\t")
                if len(parts) >= 3:
                    filepath = parts[2]
                    ext = get_file_extension(filepath)
                    language = map_extension_to_language(ext)

                    if filepath not in file_map:
                        file_map[filepath] = FileStats(
                            path=filepath,
                            extension=ext,
                            language=language,
                        )

                    fs = file_map[filepath]
                    try:
                        fs.total_insertions += int(parts[0]) if parts[0] != "-" else 0
                        fs.total_deletions += int(parts[1]) if parts[1] != "-" else 0
                    except ValueError:
                        pass
                    fs.change_count += 1
                    if commit.date:
                        if fs.last_changed is None or commit.date > fs.last_changed:
                            fs.last_changed = commit.date

        # 获取当前文件行数
        for filepath in list(file_map.keys()):
            lines_output, lines_code = run_git_command(
                ["ls-tree", "-r", "HEAD", "--name-only"], self.repo_path
            )
            if lines_code == 0 and filepath in lines_output.split("\n"):
                blame_output, blame_code = run_git_command(
                    ["show", "HEAD:" + filepath], self.repo_path, timeout=10
                )
                if blame_code == 0:
                    file_map[filepath].current_lines = len(
                        blame_output.split("\n")
                    )

        return file_map

    def get_commit_frequency(self) -> Dict[str, int]:
        """
        获取提交频率（按日期）。
        Get commit frequency by date.

        Returns:
            日期字符串到提交次数的映射 / Date string to commit count mapping
        """
        commits = self.get_commits()
        frequency: Dict[str, int] = defaultdict(int)
        for commit in commits:
            if commit.date:
                date_key = commit.date.strftime("%Y-%m-%d")
                frequency[date_key] += 1
        return dict(sorted(frequency.items()))

    def get_hourly_distribution(self) -> Dict[int, int]:
        """
        获取提交时间分布（按小时）。
        Get commit time distribution by hour.

        Returns:
            小时(0-23)到提交次数的映射 / Hour (0-23) to commit count mapping
        """
        commits = self.get_commits()
        distribution: Dict[int, int] = defaultdict(int)
        for commit in commits:
            if commit.date:
                distribution[commit.date.hour] += 1
        return dict(sorted(distribution.items()))

    def get_weekday_distribution(self) -> Dict[str, int]:
        """
        获取提交时间分布（按星期）。
        Get commit time distribution by weekday.

        Returns:
            星期名称到提交次数的映射 / Weekday name to commit count mapping
        """
        commits = self.get_commits()
        weekday_names = {
            0: "周一/Mon", 1: "周二/Tue", 2: "周三/Wed", 3: "周四/Thu",
            4: "周五/Fri", 5: "周六/Sat", 6: "周日/Sun",
        }
        distribution: Dict[str, int] = defaultdict(int)
        for commit in commits:
            if commit.date:
                name = weekday_names[commit.date.weekday()]
                distribution[name] += 1
        return dict(sorted(distribution.items(), key=lambda x: list(weekday_names.values()).index(x[0]) if x[0] in weekday_names.values() else 99))

    def get_language_stats(self) -> Dict[str, LanguageStats]:
        """
        获取按编程语言的代码统计。
        Get code statistics by programming language.

        Returns:
            语言名称到语言统计的映射 / Language name to LanguageStats mapping
        """
        file_stats = self.get_file_stats()
        lang_map: Dict[str, LanguageStats] = {}

        total_lines = sum(fs.current_lines for fs in file_stats.values())

        for fs in file_stats.values():
            if fs.language not in lang_map:
                lang_map[fs.language] = LanguageStats(
                    language=fs.language,
                    extension=fs.extension,
                )
            ls = lang_map[fs.language]
            ls.files += 1
            ls.lines += fs.current_lines
            ls.insertions += fs.total_insertions
            ls.deletions += fs.total_deletions

        # 计算百分比
        for ls in lang_map.values():
            ls.percentage = safe_divide(ls.lines, total_lines) * 100

        return dict(sorted(lang_map.items(), key=lambda x: x[1].lines, reverse=True))

    def get_total_commits(self) -> int:
        """
        获取总提交数。
        Get total commit count.

        Returns:
            总提交数 / Total commit count
        """
        output, code = run_git_command(
            ["rev-list", "--count", "HEAD"], self.repo_path
        )
        if code == 0 and output:
            return int(output)
        return 0

    def get_total_lines(self) -> Tuple[int, int, int]:
        """
        获取仓库总代码行数统计。
        Get total code line statistics for the repository.

        Returns:
            Tuple[总行数, 代码行数, 空行数] / Tuple[total, code, blank lines]
        """
        output, code = run_git_command(
            ["diff", "--shortstat", "4b825dc642cb6eb9a060e54bf899d15363d7"],
            self.repo_path,
        )
        if code != 0:
            # 回退方案：使用cloc风格的统计
            output, code = run_git_command(
                ["ls-files"], self.repo_path
            )
            if code == 0 and output:
                total = 0
                for filepath in output.split("\n"):
                    if not filepath.strip():
                        continue
                    file_output, file_code = run_git_command(
                        ["show", "HEAD:" + filepath], self.repo_path, timeout=5
                    )
                    if file_code == 0:
                        total += len(file_output.split("\n"))
                return total, total, 0
            return 0, 0, 0

        return self._parse_shortstat(output)

    def _parse_shortstat(self, output: str) -> Tuple[int, int, int]:
        """
        解析git diff --shortstat输出。
        Parse git diff --shortstat output.

        Args:
            output: shortstat输出 / shortstat output

        Returns:
            Tuple[文件数, 插入行数, 删除行数] / Tuple[files, insertions, deletions]
        """
        files = 0
        insertions = 0
        deletions = 0

        match = re.search(r"(\d+) file", output)
        if match:
            files = int(match.group(1))

        match = re.search(r"(\d+) insertion", output)
        if match:
            insertions = int(match.group(1))

        match = re.search(r"(\d+) deletion", output)
        if match:
            deletions = int(match.group(1))

        return files, insertions, deletions

    def get_recent_activity(self, days: int = 30) -> Dict[str, int]:
        """
        获取最近N天的提交活动。
        Get commit activity for the last N days.

        Args:
            days: 天数 / Number of days

        Returns:
            日期到提交次数的映射 / Date to commit count mapping
        """
        since_date = datetime.now().strftime("%Y-%m-%d")
        commits = self.get_commits(since=since_date)
        frequency: Dict[str, int] = defaultdict(int)
        for commit in commits:
            if commit.date:
                date_key = commit.date.strftime("%Y-%m-%d")
                frequency[date_key] += 1
        return dict(sorted(frequency.items()))

    def get_file_change_frequency(self, top_n: int = 20) -> List[Tuple[str, int]]:
        """
        获取文件变更频率排名。
        Get file change frequency ranking.

        Args:
            top_n: 返回前N个 / Return top N

        Returns:
            List[Tuple[文件路径, 变更次数]] / List of (filepath, change count)
        """
        file_stats = self.get_file_stats()
        sorted_files = sorted(
            file_stats.items(),
            key=lambda x: x[1].change_count,
            reverse=True,
        )
        return [(fs.path, fs.change_count) for fs in sorted_files[:top_n]]

    def get_monthly_distribution(self) -> Dict[str, int]:
        """
        获取提交月份分布。
        Get commit distribution by month.

        Returns:
            月份字符串到提交次数的映射 / Month string to commit count mapping
        """
        commits = self.get_commits()
        distribution: Dict[str, int] = defaultdict(int)
        for commit in commits:
            if commit.date:
                month_key = commit.date.strftime("%Y-%m")
                distribution[month_key] += 1
        return dict(sorted(distribution.items()))
