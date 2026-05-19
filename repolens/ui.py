"""
终端UI渲染引擎 / Terminal UI Rendering Engine

使用ANSI转义码实现彩色终端输出，提供表格、进度条、热力图、
柱状图、树形结构等可视化组件。

Uses ANSI escape codes for colorful terminal output, providing visual
components including tables, progress bars, heatmaps, bar charts,
and tree structures.
"""

import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from .utils import format_number, format_percentage, get_terminal_size, safe_divide, truncate_string


class Colors:
    """
    ANSI颜色常量类 / ANSI color constants class

    提供终端前景色、背景色和样式的ANSI转义码。
    Provides ANSI escape codes for terminal foreground, background, and styles.
    """

    # 重置 / Reset
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"
    BLINK = "\033[5m"
    REVERSE = "\033[7m"

    # 前景色 / Foreground colors
    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"
    BRIGHT_RED = "\033[91m"
    BRIGHT_GREEN = "\033[92m"
    BRIGHT_YELLOW = "\033[93m"
    BRIGHT_BLUE = "\033[94m"
    BRIGHT_MAGENTA = "\033[95m"
    BRIGHT_CYAN = "\033[96m"
    BRIGHT_WHITE = "\033[97m"

    # 背景色 / Background colors
    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"
    BG_GRAY = "\033[100m"

    @classmethod
    def disable(cls) -> None:
        """禁用所有颜色输出（用于非终端环境）。/ Disable all color output."""
        for attr_name in dir(cls):
            if attr_name.startswith("_"):
                continue
            attr = getattr(cls, attr_name)
            if isinstance(attr, str) and attr.startswith("\033["):
                setattr(cls, attr_name, "")

    @classmethod
    def is_supported(cls) -> bool:
        """
        检测终端是否支持ANSI颜色。
        Detect whether the terminal supports ANSI colors.

        Returns:
            是否支持 / Whether supported
        """
        if os.environ.get("NO_COLOR"):
            return False
        if os.environ.get("TERM") in ("dumb", ""):
            return False
        if not sys.stdout.isatty():
            return False
        return True


# 热力图颜色等级 / Heatmap color levels
HEATMAP_LEVELS = [
    (Colors.BG_GRAY, Colors.WHITE),          # 0: 无活动
    (Colors.BG_GREEN, Colors.WHITE),         # 1: 低活动
    (Colors.BRIGHT_GREEN, Colors.BLACK),     # 2: 中低活动
    (Colors.BG_YELLOW, Colors.BLACK),        # 3: 中等活动
    (Colors.BRIGHT_YELLOW, Colors.BLACK),    # 4: 中高活动
    (Colors.BG_RED, Colors.WHITE),           # 5: 高活动
]


def style(text: str, *styles: str) -> str:
    """
    为文本应用ANSI样式。
    Apply ANSI styles to text.

    Args:
        text: 原始文本 / Original text
        *styles: ANSI样式代码 / ANSI style codes

    Returns:
        带样式的文本 / Styled text
    """
    prefix = "".join(styles)
    return f"{prefix}{text}{Colors.RESET}"


def render_title(text: str, width: Optional[int] = None) -> str:
    """
    渲染标题。
    Render a title.

    Args:
        text: 标题文本 / Title text
        width: 标题宽度，默认为终端宽度 / Title width, defaults to terminal width

    Returns:
        渲染后的标题字符串 / Rendered title string
    """
    if width is None:
        width, _ = get_terminal_size()
    width = min(width, 80)

    # 居中标题
    padding = max(0, (width - len(text) - 4) // 2)
    line = style(" " * padding + "[ ", Colors.DIM) + \
           style(text, Colors.BRIGHT_CYAN, Colors.BOLD) + \
           style(" ]", Colors.DIM)

    # 下划线
    underline = style("─" * width, Colors.DIM)

    return f"\n{line}\n{underline}"


def render_section_header(text: str) -> str:
    """
    渲染小节标题。
    Render a section header.

    Args:
        text: 标题文本 / Title text

    Returns:
        渲染后的标题 / Rendered header
    """
    icon = style("●", Colors.BRIGHT_CYAN)
    title = style(f" {text}", Colors.BOLD)
    return f"\n{icon}{title}"


def render_table(
    headers: List[str],
    rows: List[List[str]],
    title: Optional[str] = None,
    max_col_width: int = 40,
) -> str:
    """
    渲染表格。
    Render a table.

    Args:
        headers: 表头列表 / Header list
        rows: 数据行列表 / Data row list
        title: 表格标题 / Table title
        max_col_width: 列最大宽度 / Maximum column width

    Returns:
        渲染后的表格字符串 / Rendered table string
    """
    if not rows and not headers:
        return ""

    # 截断过长的内容
    truncated_headers = [truncate_string(h, max_col_width) for h in headers]
    truncated_rows = [
        [truncate_string(str(cell), max_col_width) for cell in row]
        for row in rows
    ]

    # 计算列宽
    col_count = len(truncated_headers)
    col_widths = [len(h) for h in truncated_headers]
    for row in truncated_rows:
        for i, cell in enumerate(row):
            if i < col_count:
                col_widths[i] = max(col_widths[i], len(cell))

    # 构建分隔线
    def build_separator(left: str, mid: str, right: str, fill: str = "─") -> str:
        parts = [left]
        for i, w in enumerate(col_widths):
            parts.append(fill * (w + 2))
            if i < col_count - 1:
                parts.append(mid)
        parts.append(right)
        return "".join(parts)

    top = build_separator("┌", "┬", "┐")
    mid = build_separator("├", "┼", "┤")
    bottom = build_separator("└", "┴", "┘")

    # 构建表头
    header_cells = []
    for i, h in enumerate(truncated_headers):
        header_cells.append(
            style(f" {h:<{col_widths[i]}} ", Colors.BRIGHT_CYAN, Colors.BOLD)
        )
    header_line = "│".join(header_cells)
    header_line = f"│{header_line}│"

    # 构建数据行
    data_lines = []
    for row_idx, row in enumerate(truncated_rows):
        cells = []
        for i in range(col_count):
            cell_text = row[i] if i < len(row) else ""
            # 交替行颜色
            if row_idx % 2 == 0:
                cells.append(f" {cell_text:<{col_widths[i]}} ")
            else:
                cells.append(
                    style(f" {cell_text:<{col_widths[i]}} ", Colors.DIM)
                )
        line = "│".join(cells)
        data_lines.append(f"│{line}│")

    # 组装表格
    result = []
    if title:
        result.append(render_section_header(title))
    result.append(top)
    result.append(header_line)
    result.append(mid)
    for line in data_lines:
        result.append(line)
    result.append(bottom)

    return "\n".join(result)


def render_bar_chart(
    data: Dict[str, int],
    title: Optional[str] = None,
    max_width: int = 50,
    show_values: bool = True,
    horizontal: bool = True,
) -> str:
    """
    渲染柱状图。
    Render a bar chart.

    Args:
        data: 标签到数值的映射 / Label to value mapping
        title: 图表标题 / Chart title
        max_width: 柱子最大宽度 / Maximum bar width
        show_values: 是否显示数值 / Whether to show values
        horizontal: 是否水平方向 / Whether horizontal

    Returns:
        渲染后的柱状图 / Rendered bar chart
    """
    if not data:
        return ""

    sorted_items = sorted(data.items(), key=lambda x: x[1], reverse=True)
    max_value = max(item[1] for item in sorted_items) if sorted_items else 1
    if max_value == 0:
        max_value = 1

    # 计算标签宽度
    max_label_len = max(len(str(k)) for k, _ in sorted_items)

    result = []
    if title:
        result.append(render_section_header(title))

    bar_colors = [
        Colors.BRIGHT_CYAN, Colors.BRIGHT_GREEN, Colors.BRIGHT_YELLOW,
        Colors.BRIGHT_BLUE, Colors.BRIGHT_MAGENTA, Colors.BRIGHT_RED,
        Colors.CYAN, Colors.GREEN, Colors.YELLOW, Colors.BLUE,
    ]

    for idx, (label, value) in enumerate(sorted_items):
        bar_len = int(safe_divide(value, max_value) * max_width)
        if bar_len < 1 and value > 0:
            bar_len = 1

        color = bar_colors[idx % len(bar_colors)]
        bar = style("█" * bar_len, color)
        label_str = f"{label:>{max_label_len}} "

        if show_values:
            value_str = style(f" {format_number(value)}", Colors.DIM)
            result.append(f"  {label_str}{bar}{value_str}")
        else:
            result.append(f"  {label_str}{bar}")

    return "\n".join(result)


def render_heatmap(
    data: Dict[str, int],
    title: Optional[str] = None,
    cols: int = 7,
) -> str:
    """
    渲染热力图。
    Render a heatmap.

    Args:
        data: 标签到数值的映射 / Label to value mapping
        title: 热力图标题 / Heatmap title
        cols: 列数 / Number of columns

    Returns:
        渲染后的热力图 / Rendered heatmap
    """
    if not data:
        return ""

    values = list(data.values())
    max_val = max(values) if values else 1
    if max_val == 0:
        max_val = 1

    result = []
    if title:
        result.append(render_section_header(title))

    items = list(data.items())
    for i in range(0, len(items), cols):
        row_items = items[i: i + cols]
        row_str = "  "
        for label, value in row_items:
            # 计算颜色等级
            ratio = safe_divide(value, max_val)
            if ratio == 0:
                level = 0
            elif ratio < 0.2:
                level = 1
            elif ratio < 0.4:
                level = 2
            elif ratio < 0.6:
                level = 3
            elif ratio < 0.8:
                level = 4
            else:
                level = 5

            bg_color, fg_color = HEATMAP_LEVELS[level]
            cell = f"{bg_color}{fg_color} {value:>3} {Colors.RESET}"
            row_str += cell + " "

        result.append(row_str)

    # 图例
    legend = "  "
    legend_labels = ["无/None", "低/Low", "中低/Med-L", "中/Med", "中高/Med-H", "高/High"]
    for i, (bg, fg) in enumerate(HEATMAP_LEVELS):
        cell = f"{bg}{fg} {legend_labels[i][:4]} {Colors.RESET}"
        legend += cell + " "
    result.append(f"\n  {style('图例/Legend:', Colors.DIM)}")
    result.append(legend)

    return "\n".join(result)


def render_progress_bar(
    value: int,
    total: int,
    width: int = 30,
    label: str = "",
    show_percentage: bool = True,
) -> str:
    """
    渲染进度条。
    Render a progress bar.

    Args:
        value: 当前进度值 / Current progress value
        total: 总值 / Total value
        width: 进度条宽度 / Progress bar width
        label: 标签文本 / Label text
        show_percentage: 是否显示百分比 / Whether to show percentage

    Returns:
        渲染后的进度条 / Rendered progress bar
    """
    if total == 0:
        ratio = 0.0
    else:
        ratio = safe_divide(value, total)

    filled = int(ratio * width)
    empty = width - filled

    bar = style("█" * filled, Colors.BRIGHT_GREEN) + \
          style("░" * empty, Colors.DIM)

    result = f"  {label} " if label else "  "
    result += f"[{bar}]"

    if show_percentage:
        pct_str = format_percentage(ratio * 100)
        result += f" {style(pct_str, Colors.BRIGHT_CYAN)}"

    result += f" {style(f'{format_number(value)}/{format_number(total)}', Colors.DIM)}"

    return result


def render_tree(
    data: Dict[str, Any],
    prefix: str = "",
    title: Optional[str] = None,
) -> str:
    """
    渲染树形结构。
    Render a tree structure.

    Args:
        data: 树形数据字典 / Tree data dictionary
        prefix: 行前缀 / Line prefix
        title: 标题 / Title

    Returns:
        渲染后的树形结构 / Rendered tree structure
    """
    result = []
    if title:
        result.append(render_section_header(title))

    items = list(data.items())
    for i, (key, value) in enumerate(items):
        is_last = i == len(items) - 1
        connector = style("└── ", Colors.DIM) if is_last else style("├── ", Colors.DIM)

        if isinstance(value, dict):
            result.append(f"{prefix}{connector}{style(key, Colors.BRIGHT_CYAN)}")
            new_prefix = prefix + (style("    ", Colors.DIM) if is_last else style("│   ", Colors.DIM))
            subtree = render_tree(value, new_prefix)
            result.append(subtree)
        elif isinstance(value, (int, float)):
            result.append(
                f"{prefix}{connector}{style(key, Colors.WHITE)} "
                f"{style(str(value), Colors.BRIGHT_YELLOW)}"
            )
        else:
            result.append(
                f"{prefix}{connector}{style(key, Colors.WHITE)} "
                f"{style(str(value), Colors.DIM)}"
            )

    return "\n".join(result)


def render_key_value(
    data: Dict[str, str],
    title: Optional[str] = None,
    key_color: str = Colors.BRIGHT_CYAN,
    value_color: str = Colors.WHITE,
) -> str:
    """
    渲染键值对列表。
    Render a key-value list.

    Args:
        data: 键值对字典 / Key-value dictionary
        title: 标题 / Title
        key_color: 键颜色 / Key color
        value_color: 值颜色 / Value color

    Returns:
        渲染后的键值对 / Rendered key-value pairs
    """
    result = []
    if title:
        result.append(render_section_header(title))

    max_key_len = max(len(str(k)) for k in data.keys()) if data else 0

    for key, value in data.items():
        key_str = style(f"{key:>{max_key_len}}", key_color)
        val_str = style(f"  {value}", value_color)
        result.append(f"  {key_str} :{val_str}")

    return "\n".join(result)


def render_dashboard(sections: List[str]) -> str:
    """
    组合多个section为完整仪表盘。
    Combine multiple sections into a complete dashboard.

    Args:
        sections: section字符串列表 / List of section strings

    Returns:
        完整仪表盘字符串 / Complete dashboard string
    """
    width, _ = get_terminal_size()
    separator = style("═" * min(width, 80), Colors.DIM)

    parts = [separator]
    for section in sections:
        if section.strip():
            parts.append(section)
            parts.append(separator)

    return "\n".join(parts)


def render_sparkline(data: List[int], width: int = 40) -> str:
    """
    渲染迷你趋势图（sparkline）。
    Render a mini sparkline chart.

    Args:
        data: 数据点列表 / List of data points
        width: 输出宽度 / Output width

    Returns:
        sparkline字符串 / Sparkline string
    """
    if not data:
        return style("▁" * width, Colors.DIM)

    max_val = max(data) if data else 1
    if max_val == 0:
        max_val = 1

    bars = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]

    result = []
    for value in data:
        idx = int(safe_divide(value, max_val) * (len(bars) - 1))
        result.append(style(bars[idx], Colors.BRIGHT_GREEN))

    return "".join(result)


def render_commit_timeline(
    commits: List[Tuple[str, str, str]],
    max_items: int = 10,
) -> str:
    """
    渲染提交时间线。
    Render a commit timeline.

    Args:
        commits: List[Tuple[hash, author, message]] 提交列表 / Commit list
        max_items: 最大显示数量 / Maximum items to display

    Returns:
        时间线字符串 / Timeline string
    """
    result = [render_section_header("最近提交 / Recent Commits")]

    for i, (commit_hash, author, message) in enumerate(commits[:max_items]):
        is_last = i == min(len(commits), max_items) - 1
        connector = style("└──", Colors.DIM) if is_last else style("├──", Colors.DIM)
        vertical = style("│", Colors.DIM) if not is_last else style(" ", Colors.DIM)

        hash_str = style(commit_hash[:7], Colors.BRIGHT_YELLOW)
        author_str = style(f"({truncate_string(author, 15)})", Colors.BRIGHT_CYAN)
        msg_str = truncate_string(message, 50)

        result.append(f"  {vertical}")
        result.append(f"  {connector} {hash_str} {author_str}")
        result.append(f"  {vertical}   {style(msg_str, Colors.WHITE)}")

    return "\n".join(result)


def clear_screen() -> None:
    """
    清除终端屏幕。
    Clear the terminal screen.
    """
    print("\033[2J\033[H", end="")


def print_colored(text: str, *styles: str) -> None:
    """
    打印带颜色的文本。
    Print colored text.

    Args:
        text: 文本内容 / Text content
        *styles: ANSI样式 / ANSI styles
    """
    print(style(text, *styles))
