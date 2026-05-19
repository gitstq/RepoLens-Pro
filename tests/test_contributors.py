"""
贡献者模块测试 / Contributors Module Tests

测试贡献者分析功能，包括贡献者画像、排名、文件类型分析等。
Tests contributor analysis functionality including contributor profiles,
rankings, file type analysis, etc.
"""

import os
import sys
import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repolens.analyzer import GitAnalyzer
from repolens.contributors import ContributorAnalyzer, ContributorProfile


class TestContributorProfile(unittest.TestCase):
    """测试ContributorProfile数据类 / Test ContributorProfile dataclass."""

    def test_defaults(self) -> None:
        """测试默认值。/ Test defaults."""
        profile = ContributorProfile()
        self.assertEqual(profile.name, "")
        self.assertEqual(profile.total_commits, 0)
        self.assertEqual(profile.total_insertions, 0)
        self.assertIsNone(profile.first_commit_date)
        self.assertEqual(profile.monthly_trend, {})


class TestContributorAnalyzer(unittest.TestCase):
    """测试ContributorAnalyzer / Test ContributorAnalyzer."""

    def setUp(self) -> None:
        self.mock_validate_patcher = patch("repolens.analyzer.validate_git_repo")
        self.mock_validate = self.mock_validate_patcher.start()
        self.mock_validate.return_value = True
        self.mock_run_patcher = patch("repolens.analyzer.run_git_command")
        self.mock_run = self.mock_run_patcher.start()

    def tearDown(self) -> None:
        self.mock_validate_patcher.stop()
        self.mock_run_patcher.stop()

    def test_get_contributor_profiles_empty(self) -> None:
        """测试空仓库贡献者画像。/ Test empty repo contributor profiles."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.get_contributor_profiles()
        self.assertEqual(result, [])

    def test_get_contributor_profiles_with_data(self) -> None:
        """测试有数据时贡献者画像。/ Test contributor profiles with data."""
        log_output = (
            "abc123|a|User1|u1@t.com|2024-01-01T09:00:00+08:00|Msg\n"
            "\t10\t2\tfile.py\n"
            "def456|d|User2|u2@t.com|2024-01-02T14:00:00+08:00|Msg\n"
            "\t5\t1\tfile.py\n"
            "ghi789|g|User1|u1@t.com|2024-01-03T10:00:00+08:00|Msg\n"
            "\t3\t0\tfile.py\n"
        )
        self.mock_run.return_value = (log_output, 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        profiles = contrib.get_contributor_profiles()
        self.assertEqual(len(profiles), 2)
        # User1排在前面
        self.assertEqual(profiles[0].name, "User1")
        self.assertEqual(profiles[0].total_commits, 2)
        self.assertEqual(profiles[0].total_insertions, 13)

    def test_get_contributor_ranking_empty(self) -> None:
        """测试空仓库排名。/ Test empty repo ranking."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.get_contributor_ranking()
        self.assertEqual(result, [])

    def test_render_contributor_overview_empty(self) -> None:
        """测试空仓库概览渲染。/ Test empty repo overview rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.render_contributor_overview()
        self.assertIsInstance(result, str)

    def test_render_contributor_detail_empty(self) -> None:
        """测试空仓库详情渲染。/ Test empty repo detail rendering."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.render_contributor_detail()
        self.assertIsInstance(result, str)

    def test_render_contributor_detail_not_found(self) -> None:
        """测试未找到贡献者。/ Test contributor not found."""
        # 需要有贡献者数据但搜索不到的情况
        log_output = (
            "abc123|a|User1|u1@t.com|2024-01-01T09:00:00+08:00|Msg\n"
            "\t10\t2\tfile.py\n"
        )
        self.mock_run.return_value = (log_output, 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.render_contributor_detail("NonExistent")
        self.assertIn("NonExistent", result)

    def test_render_collaboration_matrix_few_contributors(self) -> None:
        """测试少量贡献者协作矩阵。/ Test few contributors collaboration matrix."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.render_collaboration_matrix()
        self.assertIsInstance(result, str)

    def test_get_contributor_file_types_empty(self) -> None:
        """测试空仓库文件类型。/ Test empty repo file types."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        contrib = ContributorAnalyzer(analyzer)
        result = contrib.get_contributor_file_types("test@test.com")
        self.assertEqual(result, {})


if __name__ == "__main__":
    unittest.main()
