"""
CLI入口模块 / CLI Entry Module

提供命令行参数解析和命令路由，支持dashboard、contributors、
stats、branches、export等子命令。

Provides command-line argument parsing and command routing, supporting
subcommands: dashboard, contributors, stats, branches, export.
"""

import argparse
import sys
from typing import List, Optional

from . import __version__
from .analyzer import GitAnalyzer
from .contributors import ContributorAnalyzer
from .report import ReportGenerator
from .stats import CodeStatsAnalyzer
from .ui import Colors, style


def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器。
    Create the command-line argument parser.

    Returns:
        配置好的ArgumentParser实例 / Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        prog="repolens",
        description="RepoLens - 轻量级终端Git仓库智能洞察仪表盘\n"
                    "RepoLens - Lightweight Terminal Git Repository Intelligence Dashboard",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "示例 / Examples:\n"
            "  repolens                          # 当前仓库完整仪表盘\n"
            "  repolens dashboard -p /path/to/repo  # 指定仓库路径\n"
            "  repolens contributors --top 10    # 贡献者分析\n"
            "  repolens stats                    # 代码统计\n"
            "  repolens branches                 # 分支分析\n"
            "  repolens export --format json -o report.json  # 导出JSON\n"
            "  repolens export --format markdown -o report.md # 导出Markdown\n"
        ),
    )

    parser.add_argument(
        "-V", "--version",
        action="version",
        version=f"RepoLens v{__version__}",
    )

    # 全局选项
    parser.add_argument(
        "-p", "--path",
        type=str,
        default=".",
        help="Git仓库路径 / Git repository path (default: current directory)",
    )
    parser.add_argument(
        "--since",
        type=str,
        default=None,
        help="起始日期 / Start date (e.g., 2024-01-01)",
    )
    parser.add_argument(
        "--until",
        type=str,
        default=None,
        help="结束日期 / End date (e.g., 2024-12-31)",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        default=False,
        help="禁用彩色输出 / Disable colored output",
    )

    # 子命令
    subparsers = parser.add_subparsers(
        dest="command",
        help="子命令 / Subcommand",
    )

    # dashboard 子命令
    dash_parser = subparsers.add_parser(
        "dashboard",
        aliases=["dash"],
        help="完整仪表盘 / Full dashboard",
    )

    # contributors 子命令
    contrib_parser = subparsers.add_parser(
        "contributors",
        aliases=["contrib"],
        help="贡献者分析 / Contributor analysis",
    )
    contrib_parser.add_argument(
        "--top",
        type=int,
        default=10,
        help="显示前N个贡献者 / Show top N contributors (default: 10)",
    )
    contrib_parser.add_argument(
        "--detail",
        action="store_true",
        default=False,
        help="显示详细信息 / Show detailed info",
    )
    contrib_parser.add_argument(
        "--name",
        type=str,
        default=None,
        help="指定贡献者名称 / Specify contributor name",
    )

    # stats 子命令
    stats_parser = subparsers.add_parser(
        "stats",
        help="代码统计 / Code statistics",
    )
    stats_parser.add_argument(
        "--type",
        type=str,
        choices=["language", "directory", "trend", "files", "size", "all"],
        default="all",
        help="统计类型 / Statistics type (default: all)",
    )
    stats_parser.add_argument(
        "--period",
        type=str,
        choices=["monthly", "weekly"],
        default="monthly",
        help="趋势周期 / Trend period (default: monthly)",
    )

    # branches 子命令
    branch_parser = subparsers.add_parser(
        "branches",
        aliases=["branch"],
        help="分支分析 / Branch analysis",
    )

    # export 子命令
    export_parser = subparsers.add_parser(
        "export",
        help="导出报告 / Export report",
    )
    export_parser.add_argument(
        "-f", "--format",
        type=str,
        choices=["json", "markdown", "md"],
        default="json",
        help="输出格式 / Output format (default: json)",
    )
    export_parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        help="输出文件路径 / Output file path",
    )

    return parser


def handle_dashboard(args: argparse.Namespace, analyzer: GitAnalyzer) -> None:
    """
    处理dashboard子命令。
    Handle the dashboard subcommand.

    Args:
        args: 命令行参数 / Command-line arguments
        analyzer: Git分析器 / Git analyzer
    """
    report = ReportGenerator(analyzer)
    output = report.generate_dashboard()
    print(output)


def handle_contributors(args: argparse.Namespace, analyzer: GitAnalyzer) -> None:
    """
    处理contributors子命令。
    Handle the contributors subcommand.

    Args:
        args: 命令行参数 / Command-line arguments
        analyzer: Git分析器 / Git analyzer
    """
    contrib_analyzer = ContributorAnalyzer(analyzer)

    if args.detail or args.name:
        output = contrib_analyzer.render_contributor_detail(args.name)
    else:
        output = contrib_analyzer.render_contributor_overview()
        output += "\n"
        output += contrib_analyzer.render_collaboration_matrix()

    print(output)


def handle_stats(args: argparse.Namespace, analyzer: GitAnalyzer) -> None:
    """
    处理stats子命令。
    Handle the stats subcommand.

    Args:
        args: 命令行参数 / Command-line arguments
        analyzer: Git分析器 / Git analyzer
    """
    stats_analyzer = CodeStatsAnalyzer(analyzer)
    stat_type = args.type
    period = args.period

    sections = []

    if stat_type in ("all", "language"):
        sections.append(stats_analyzer.render_language_stats())

    if stat_type in ("all", "directory"):
        sections.append(stats_analyzer.render_directory_tree())

    if stat_type in ("all", "trend"):
        sections.append(stats_analyzer.render_change_trend(period))

    if stat_type in ("all", "files"):
        sections.append(stats_analyzer.render_top_files())

    if stat_type in ("all", "size"):
        sections.append(stats_analyzer.render_file_size_stats())

    print("\n".join(sections))


def handle_branches(args: argparse.Namespace, analyzer: GitAnalyzer) -> None:
    """
    处理branches子命令。
    Handle the branches subcommand.

    Args:
        args: 命令行参数 / Command-line arguments
        analyzer: Git分析器 / Git analyzer
    """
    report = ReportGenerator(analyzer)
    output = report._render_branch_analysis()
    print(output)


def handle_export(args: argparse.Namespace, analyzer: GitAnalyzer) -> None:
    """
    处理export子命令。
    Handle the export subcommand.

    Args:
        args: 命令行参数 / Command-line arguments
        analyzer: Git分析器 / Git analyzer
    """
    report = ReportGenerator(analyzer)
    fmt = args.format
    output_path = args.output

    if fmt == "json":
        if output_path:
            report.export_json(output_path)
            print(style(f"  JSON报告已导出至 / JSON report exported to: {output_path}", Colors.BRIGHT_GREEN))
        else:
            print(report.export_json())
    else:  # markdown or md
        if output_path:
            report.export_markdown(output_path)
            print(style(f"  Markdown报告已导出至 / Markdown report exported to: {output_path}", Colors.BRIGHT_GREEN))
        else:
            print(report.export_markdown())


def main(argv: Optional[List[str]] = None) -> int:
    """
    CLI主入口函数。
    CLI main entry function.

    Args:
        argv: 命令行参数列表，None则使用sys.argv
              Command-line argument list, None to use sys.argv

    Returns:
        退出码 / Exit code
    """
    parser = create_parser()
    args = parser.parse_args(argv)

    # 处理颜色设置
    if args.no_color or not Colors.is_supported():
        Colors.disable()

    # 如果没有子命令，默认执行dashboard
    command = args.command or "dashboard"

    try:
        # 初始化分析器
        analyzer = GitAnalyzer(args.path)

        # 路由到对应的处理函数
        handlers = {
            "dashboard": handle_dashboard,
            "dash": handle_dashboard,
            "contributors": handle_contributors,
            "contrib": handle_contributors,
            "stats": handle_stats,
            "branches": handle_branches,
            "branch": handle_branches,
            "export": handle_export,
        }

        handler = handlers.get(command)
        if handler:
            handler(args, analyzer)
        else:
            parser.print_help()
            return 1

        return 0

    except ValueError as e:
        print(style(f"  错误 / Error: {e}", Colors.RED), file=sys.stderr)
        return 1
    except FileNotFoundError as e:
        print(style(f"  错误 / Error: {e}", Colors.RED), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print(style("\n  已取消 / Cancelled", Colors.YELLOW), file=sys.stderr)
        return 130
    except Exception as e:
        print(style(f"  未知错误 / Unexpected error: {e}", Colors.RED), file=sys.stderr)
        return 1
