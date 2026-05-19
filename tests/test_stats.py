"""
统计模块测试 / Stats Module Tests

测试代码统计分析功能，包括语言分布、目录统计、变更趋势等。
Tests code statistics analysis functionality including language
distribution, directory statistics, change trends, etc.
"""

import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repolens.analyzer import FileStats, GitAnalyzer, LanguageStats
from repolens.stats import CodeStatsAnalyzer, CodeTrend, DirectoryStats


class TestDirectoryStats(unittest.TestCase):
    """测试DirectoryStats数据类 / Test DirectoryStats dataclass."""

    def test_defaults(self) -> None:
        """测试默认值。/ Test defaults."""
        ds = DirectoryStats()
        self.assertEqual(ds.path, "")
        self.assertEqual(ds.files, 0)
        self.assertEqual(ds.total_lines, 0)
        self.assertEqual(ds.subdirectories, {})


class TestCodeTrend(unittest.TestCase):
    """测试CodeTrend数据类 / Test CodeTrend dataclass."""

    def test_defaults(self) -> None:
        """测试默认值。/ Test defaults."""
        ct = CodeTrend()
        self.assertEqual(ct.period, "")
        self.assertEqual(ct.commits, 0)
        self.assertEqual(ct.net_lines, 0)


class TestCodeStatsAnalyzer(unittest.TestCase):
    """测试CodeStatsAnalyzer / Test CodeStatsAnalyzer."""

    def setUp(self) -> None:
        self.mock_validate_patcher = patch("repolens.analyzer.validate_git_repo")
        self.mock_validate = self.mock_validate_patcher.start()
        self.mock_validate.return_value = True
        self.mock_run_patcher = patch("repolens.analyzer.run_git_command")
        self.mock_run = self.mock_run_patcher.start()

    def tearDown(self) -> None:
        self.mock_validate_patcher.stop()
        self.mock_run_patcher.stop()

    def test_get_language_breakdown_empty(self) -> None:
        """测试空仓库语言分布。/ Test empty repo language breakdown."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.get_language_breakdown()
        self.assertEqual(result, {})

    def test_get_directory_stats_empty(self) -> None:
        """测试空仓库目录统计。/ Test empty repo directory stats."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.get_directory_stats()
        self.assertEqual(result.path, ".")
        self.assertEqual(result.files, 0)

    def test_get_file_size_distribution_empty(self) -> None:
        """测试空仓库文件大小分布。/ Test empty repo file size distribution."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.get_file_size_distribution()
        self.assertEqual(result, {})

    def test_get_code_change_trend_empty(self) -> None:
        """测试空仓库变更趋势。/ Test empty repo change trend."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.get_code_change_trend()
        self.assertEqual(result, [])

    def test_get_top_changed_files_empty(self) -> None:
        """测试空仓库高频文件。/ Test empty repo top changed files."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.get_top_changed_files()
        self.assertEqual(result, [])

    def test_render_language_stats_empty(self) -> None:
        """测试空仓库语言统计渲染。/ Test empty repo language stats rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.render_language_stats()
        self.assertIsInstance(result, str)

    def test_render_directory_tree_empty(self) -> None:
        """测试空仓库目录树渲染。/ Test empty repo directory tree rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.render_directory_tree()
        self.assertIsInstance(result, str)

    def test_render_change_trend_empty(self) -> None:
        """测试空仓库趋势渲染。/ Test empty repo trend rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.render_change_trend()
        self.assertIsInstance(result, str)

    def test_render_file_size_stats_empty(self) -> None:
        """测试空仓库文件大小渲染。/ Test empty repo file size rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.render_file_size_stats()
        self.assertIsInstance(result, str)

    def test_render_top_files_empty(self) -> None:
        """测试空仓库高频文件渲染。/ Test empty repo top files rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        stats = CodeStatsAnalyzer(analyzer)
        result = stats.render_top_files()
        self.assertIsInstance(result, str)


if __name__ == "__main__":
    unittest.main()
