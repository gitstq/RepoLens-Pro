"""
工具函数模块 / Utility Functions Module

提供RepoLens项目中通用的工具函数，包括时间处理、数据格式化、
文件路径处理等辅助功能。

Provides common utility functions for the RepoLens project, including
time processing, data formatting, file path handling, etc.
"""

import os
import re
import subprocess
import sys
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple


def run_git_command(
    args: List[str],
    repo_path: str = ".",
    timeout: int = 30
) -> Tuple[str, int]:
    """
    执行Git命令并返回输出和退出码。
    Execute a Git command and return output and exit code.

    Args:
        args: Git命令参数列表 / Git command argument list
        repo_path: 仓库路径 / Repository path
        timeout: 超时时间（秒）/ Timeout in seconds

    Returns:
        Tuple[输出内容, 退出码] / Tuple[output content, exit code]

    Raises:
        FileNotFoundError: 当git命令不存在时 / When git command is not found
        subprocess.TimeoutExpired: 当命令超时时 / When command times out
    """
    cmd = ["git", "-C", repo_path] + args
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace"
        )
        return result.stdout.strip(), result.returncode
    except FileNotFoundError:
        raise FileNotFoundError(
            "Git命令未找到，请确保已安装Git。/ "
            "Git command not found. Please ensure Git is installed."
        )
    except subprocess.TimeoutExpired:
        raise subprocess.TimeoutExpired(
            cmd, timeout,
            f"Git命令执行超时（{timeout}秒）。/ "
            f"Git command timed out ({timeout}s)."
        )


def validate_git_repo(repo_path: str) -> bool:
    """
    验证给定路径是否为有效的Git仓库。
    Validate whether the given path is a valid Git repository.

    Args:
        repo_path: 待验证的路径 / Path to validate

    Returns:
        是否为有效Git仓库 / Whether it's a valid Git repo
    """
    output, code = run_git_command(["rev-parse", "--is-inside-work-tree"], repo_path)
    return code == 0 and output == "true"


def get_repo_name(repo_path: str) -> str:
    """
    获取仓库的名称。
    Get the repository name.

    Args:
        repo_path: 仓库路径 / Repository path

    Returns:
        仓库名称 / Repository name
    """
    abs_path = os.path.abspath(repo_path)
    return os.path.basename(abs_path)


def get_repo_remote_url(repo_path: str) -> Optional[str]:
    """
    获取仓库的远程URL。
    Get the remote URL of the repository.

    Args:
        repo_path: 仓库路径 / Repository path

    Returns:
        远程URL，若不存在则返回None / Remote URL, or None if not set
    """
    output, code = run_git_command(
        ["config", "--get", "remote.origin.url"], repo_path
    )
    if code == 0 and output:
        return output
    return None


def parse_date(date_str: str) -> Optional[datetime]:
    """
    解析Git日期字符串为datetime对象。
    Parse a Git date string into a datetime object.

    Args:
        date_str: Git格式的日期字符串 / Git-formatted date string

    Returns:
        datetime对象，解析失败返回None / datetime object, None on failure
    """
    formats = [
        "%Y-%m-%d %H:%M:%S %z",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d",
    ]
    # 处理Git的时区格式 (e.g., +0800)
    date_str = re.sub(r'(\d{2})(\d{2})$', r'\1:\2', date_str)
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except (ValueError, TypeError):
            continue
    return None


def format_number(num: int) -> str:
    """
    格式化数字，添加千位分隔符。
    Format a number with thousand separators.

    Args:
        num: 待格式化的数字 / Number to format

    Returns:
        格式化后的字符串 / Formatted string
    """
    return f"{num:,}"


def format_percentage(value: float, decimals: int = 1) -> str:
    """
    格式化百分比。
    Format a percentage value.

    Args:
        value: 百分比值（0-100）/ Percentage value (0-100)
        decimals: 小数位数 / Number of decimal places

    Returns:
        格式化后的百分比字符串 / Formatted percentage string
    """
    return f"{value:.{decimals}f}%"


def format_duration(seconds: int) -> str:
    """
    格式化时间间隔。
    Format a time duration.

    Args:
        seconds: 秒数 / Number of seconds

    Returns:
        人类可读的时间字符串 / Human-readable time string
    """
    if seconds < 60:
        return f"{seconds}秒/s"
    elif seconds < 3600:
        minutes = seconds // 60
        return f"{minutes}分钟/min"
    elif seconds < 86400:
        hours = seconds // 3600
        return f"{hours}小时/hr"
    else:
        days = seconds // 86400
        return f"{days}天/days"


def get_file_extension(filename: str) -> str:
    """
    获取文件扩展名（小写，不含点号）。
    Get the file extension (lowercase, without dot).

    Args:
        filename: 文件名 / Filename

    Returns:
        扩展名字符串，无扩展名返回空串 / Extension string, empty if none
    """
    _, ext = os.path.splitext(filename)
    return ext.lower().lstrip(".")


def map_extension_to_language(ext: str) -> str:
    """
    将文件扩展名映射到编程语言名称。
    Map a file extension to a programming language name.

    Args:
        ext: 文件扩展名 / File extension

    Returns:
        编程语言名称 / Programming language name
    """
    mapping = {
        "py": "Python",
        "js": "JavaScript",
        "ts": "TypeScript",
        "jsx": "JSX",
        "tsx": "TSX",
        "java": "Java",
        "c": "C",
        "h": "C/C++ Header",
        "cpp": "C++",
        "cc": "C++",
        "cxx": "C++",
        "hpp": "C++ Header",
        "cs": "C#",
        "go": "Go",
        "rs": "Rust",
        "rb": "Ruby",
        "php": "PHP",
        "swift": "Swift",
        "kt": "Kotlin",
        "scala": "Scala",
        "r": "R",
        "m": "Objective-C",
        "mm": "Objective-C++",
        "sh": "Shell",
        "bash": "Shell",
        "zsh": "Shell",
        "fish": "Shell",
        "ps1": "PowerShell",
        "bat": "Batch",
        "cmd": "Batch",
        "html": "HTML",
        "htm": "HTML",
        "css": "CSS",
        "scss": "SCSS",
        "sass": "Sass",
        "less": "Less",
        "sql": "SQL",
        "json": "JSON",
        "yaml": "YAML",
        "yml": "YAML",
        "toml": "TOML",
        "xml": "XML",
        "md": "Markdown",
        "rst": "reStructuredText",
        "tex": "LaTeX",
        "lua": "Lua",
        "vim": "VimScript",
        "dockerfile": "Dockerfile",
        "makefile": "Makefile",
        "cmake": "CMake",
        "gradle": "Gradle",
        "proto": "Protocol Buffers",
        "graphql": "GraphQL",
        "vue": "Vue",
        "svelte": "Svelte",
    }
    return mapping.get(ext.lower(), ext.upper() if ext else "Other")


def truncate_string(text: str, max_length: int, suffix: str = "...") -> str:
    """
    截断字符串到指定长度。
    Truncate a string to the specified length.

    Args:
        text: 原始字符串 / Original string
        max_length: 最大长度 / Maximum length
        suffix: 截断后缀 / Truncation suffix

    Returns:
        截断后的字符串 / Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def calculate_relative_time(dt: datetime) -> str:
    """
    计算相对时间描述。
    Calculate a relative time description.

    Args:
        dt: 目标时间 / Target datetime

    Returns:
        相对时间描述字符串 / Relative time description string
    """
    now = datetime.now(dt.tzinfo) if dt.tzinfo else datetime.now()
    delta = now - dt
    seconds = int(delta.total_seconds())

    if seconds < 0:
        return "未来/future"
    elif seconds < 60:
        return f"{seconds}秒前"
    elif seconds < 3600:
        return f"{seconds // 60}分钟前"
    elif seconds < 86400:
        return f"{seconds // 3600}小时前"
    elif seconds < 2592000:
        return f"{seconds // 86400}天前"
    elif seconds < 31536000:
        return f"{seconds // 2592000}个月前"
    else:
        return f"{seconds // 31536000}年前"


def get_terminal_size() -> Tuple[int, int]:
    """
    获取终端尺寸。
    Get the terminal size.

    Returns:
        Tuple[列数, 行数] / Tuple[columns, rows]
    """
    try:
        size = os.get_terminal_size()
        return size.columns, size.lines
    except OSError:
        return 80, 24


def safe_divide(numerator: int, denominator: int) -> float:
    """
    安全除法，避免除零错误。
    Safe division to avoid division by zero.

    Args:
        numerator: 分子 / Numerator
        denominator: 分母 / Denominator

    Returns:
        除法结果，分母为零返回0.0 / Division result, 0.0 if denominator is zero
    """
    if denominator == 0:
        return 0.0
    return numerator / denominator


def group_by_field(
    items: List[Dict], field: str
) -> Dict[str, List[Dict]]:
    """
    按指定字段对字典列表进行分组。
    Group a list of dictionaries by a specified field.

    Args:
        items: 字典列表 / List of dictionaries
        field: 分组字段名 / Grouping field name

    Returns:
        分组后的字典 / Grouped dictionary
    """
    result: Dict[str, List[Dict]] = {}
    for item in items:
        key = str(item.get(field, "unknown"))
        if key not in result:
            result[key] = []
        result[key].append(item)
    return result


def is_valid_date_range(since: Optional[str], until: Optional[str]) -> bool:
    """
    验证日期范围是否有效。
    Validate whether a date range is valid.

    Args:
        since: 起始日期字符串 / Start date string
        until: 结束日期字符串 / End date string

    Returns:
        日期范围是否有效 / Whether the date range is valid
    """
    if since and until:
        since_dt = parse_date(since)
        until_dt = parse_date(until)
        if since_dt and until_dt and since_dt > until_dt:
            return False
    return True
