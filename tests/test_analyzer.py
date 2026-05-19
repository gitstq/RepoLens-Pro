"""
分析引擎测试 / Analyzer Engine Tests

测试GitAnalyzer核心功能，包括提交解析、贡献者统计、分支分析等。
Tests GitAnalyzer core functionality including commit parsing,
contributor statistics, branch analysis, etc.
"""

import os
import sys
import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repolens.analyzer import (
    BranchInfo,
    CommitInfo,
    ContributorStats,
    FileStats,
    GitAnalyzer,
    LanguageStats,
)


class TestCommitInfo(unittest.TestCase):
    """测试CommitInfo数据类 / Test CommitInfo dataclass."""

    def test_commit_info_creation(self) -> None:
        """测试CommitInfo创建。/ Test CommitInfo creation."""
        commit = CommitInfo(
            hash="abc123",
            short_hash="abc",
            author="Test User",
            author_email="test@example.com",
            date=datetime(2024, 1, 1, 12, 0, 0),
            message="Test commit",
            files_changed=3,
            insertions=10,
            deletions=5,
        )
        self.assertEqual(commit.hash, "abc123")
        self.assertEqual(commit.author, "Test User")
        self.assertEqual(commit.insertions, 10)
        self.assertEqual(commit.deletions, 5)
        self.assertEqual(commit.files_changed, 3)

    def test_commit_info_defaults(self) -> None:
        """测试CommitInfo默认值。/ Test CommitInfo defaults."""
        commit = CommitInfo()
        self.assertEqual(commit.hash, "")
        self.assertIsNone(commit.date)
        self.assertEqual(commit.insertions, 0)


class TestGitAnalyzerInit(unittest.TestCase):
    """测试GitAnalyzer初始化 / Test GitAnalyzer initialization."""

    @patch("repolens.analyzer.validate_git_repo")
    def test_init_valid_repo(self, mock_validate: MagicMock) -> None:
        """测试有效仓库初始化。/ Test valid repo initialization."""
        mock_validate.return_value = True
        analyzer = GitAnalyzer("/fake/path")
        self.assertEqual(analyzer.repo_path, os.path.abspath("/fake/path"))

    @patch("repolens.analyzer.validate_git_repo")
    def test_init_invalid_repo(self, mock_validate: MagicMock) -> None:
        """测试无效仓库初始化。/ Test invalid repo initialization."""
        mock_validate.return_value = False
        with self.assertRaises(ValueError):
            GitAnalyzer("/invalid/path")


class TestGitAnalyzerMethods(unittest.TestCase):
    """测试GitAnalyzer方法 / Test GitAnalyzer methods."""

    def setUp(self) -> None:
        """测试前准备。/ Setup before tests."""
        self.mock_validate_patcher = patch("repolens.analyzer.validate_git_repo")
        self.mock_validate = self.mock_validate_patcher.start()
        self.mock_validate.return_value = True

        self.mock_run_patcher = patch("repolens.analyzer.run_git_command")
        self.mock_run = self.mock_run_patcher.start()

    def tearDown(self) -> None:
        """测试后清理。/ Teardown after tests."""
        self.mock_validate_patcher.stop()
        self.mock_run_patcher.stop()

    def test_get_commits_empty(self) -> None:
        """测试空仓库获取提交。/ Test get commits from empty repo."""
        self.mock_run.return_value = ("", 0)
        analyzer = GitAnalyzer("/fake")
        commits = analyzer.get_commits()
        self.assertEqual(commits, [])

    def test_get_commits_with_data(self) -> None:
        """测试有数据时获取提交。/ Test get commits with data."""
        log_output = (
            "abc123def456|abc|Test User|test@example.com|2024-01-01T12:00:00+08:00|Initial commit\n"
            "\t10\t2\tsrc/main.py\n"
            "def789ghi012|def|Another User|another@example.com|2024-01-02T10:00:00+08:00|Add feature\n"
            "\t5\t1\tsrc/utils.py\n"
        )
        self.mock_run.return_value = (log_output, 0)
        analyzer = GitAnalyzer("/fake")
        commits = analyzer.get_commits()
        self.assertEqual(len(commits), 2)
        self.assertEqual(commits[0].author, "Test User")
        self.assertEqual(commits[0].insertions, 10)
        self.assertEqual(commits[1].author, "Another User")

    def test_get_total_commits(self) -> None:
        """测试获取总提交数。/ Test get total commits."""
        self.mock_run.return_value = ("42", 0)
        analyzer = GitAnalyzer("/fake")
        total = analyzer.get_total_commits()
        self.assertEqual(total, 42)

    def test_get_total_commits_error(self) -> None:
        """测试获取总提交数失败。/ Test get total commits on error."""
        self.mock_run.return_value = ("", 1)
        analyzer = GitAnalyzer("/fake")
        total = analyzer.get_total_commits()
        self.assertEqual(total, 0)

    def test_get_hourly_distribution(self) -> None:
        """测试获取小时分布。/ Test get hourly distribution."""
        log_output = (
            "abc123|abc|User|test@test.com|2024-01-01T09:00:00+08:00|Msg\n"
            "\t1\t0\tfile.py\n"
            "def456|def|User|test@test.com|2024-01-01T14:00:00+08:00|Msg\n"
            "\t1\t0\tfile.py\n"
            "ghi789|ghi|User|test@test.com|2024-01-01T09:30:00+08:00|Msg\n"
            "\t1\t0\tfile.py\n"
        )
        self.mock_run.return_value = (log_output, 0)
        analyzer = GitAnalyzer("/fake")
        dist = analyzer.get_hourly_distribution()
        self.assertEqual(dist[9], 2)
        self.assertEqual(dist[14], 1)

    def test_get_weekday_distribution(self) -> None:
        """测试获取星期分布。/ Test get weekday distribution."""
        # 2024-01-01 是周一
        log_output = (
            "abc123|abc|User|test@test.com|2024-01-01T12:00:00+08:00|Msg\n"
            "\t1\t0\tfile.py\n"
            "def456|def|User|test@test.com|2024-01-02T12:00:00+08:00|Msg\n"
            "\t1\t0\tfile.py\n"
        )
        self.mock_run.return_value = (log_output, 0)
        analyzer = GitAnalyzer("/fake")
        dist = analyzer.get_weekday_distribution()
        self.assertIn("周一/Mon", dist)
        self.assertIn("周二/Tue", dist)

    def test_get_contributors(self) -> None:
        """测试获取贡献者。/ Test get contributors."""
        log_output = (
            "abc123|abc|User1|user1@test.com|2024-01-01T12:00:00+08:00|Msg\n"
            "\t10\t2\tfile.py\n"
            "def456|def|User2|user2@test.com|2024-01-02T12:00:00+08:00|Msg\n"
            "\t5\t1\tfile.py\n"
            "ghi789|ghi|User1|user1@test.com|2024-01-03T12:00:00+08:00|Msg\n"
            "\t3\t0\tfile.py\n"
        )
        self.mock_run.return_value = (log_output, 0)
        analyzer = GitAnalyzer("/fake")
        contributors = analyzer.get_contributors()
        self.assertEqual(len(contributors), 2)
        # User1有2次提交，应排在前面
        self.assertEqual(contributors[0].email, "user1@test.com")
        self.assertEqual(contributors[0].commits, 2)

    def test_get_branches(self) -> None:
        """测试获取分支信息。/ Test get branches."""
        self.mock_run.side_effect = [
            ("* main    abc123def message1\n  feature  def456ghi message2\n", 0),  # branch -v
            ("main", 0),  # rev-parse HEAD
            ("2024-01-01T12:00:00+08:00", 0),  # log date main
            ("User", 0),  # log author main
            ("10", 0),  # rev-list count main
            ("2024-01-02T12:00:00+08:00", 0),  # log date feature
            ("User2", 0),  # log author feature
            ("5", 0),  # rev-list count feature
            ("", 0),  # branch -r (empty)
        ]
        analyzer = GitAnalyzer("/fake")
        branches = analyzer.get_branches()
        self.assertEqual(len(branches), 2)
        self.assertTrue(any(b.is_current for b in branches))


class TestParseLogOutput(unittest.TestCase):
    """测试日志输出解析 / Test log output parsing."""

    def setUp(self) -> None:
        self.mock_validate_patcher = patch("repolens.analyzer.validate_git_repo")
        self.mock_validate = self.mock_validate_patcher.start()
        self.mock_validate.return_value = True
        self.mock_run_patcher = patch("repolens.analyzer.run_git_command")
        self.mock_run = self.mock_run_patcher.start()

    def tearDown(self) -> None:
        self.mock_validate_patcher.stop()
        self.mock_run_patcher.stop()

    def test_parse_empty_output(self) -> None:
        """测试解析空输出。/ Test parsing empty output."""
        analyzer = GitAnalyzer("/fake")
        commits = analyzer._parse_log_output("")
        self.assertEqual(commits, [])

    def test_parse_single_commit(self) -> None:
        """测试解析单个提交。/ Test parsing single commit."""
        output = "abc123|a|User|u@t.com|2024-01-01T12:00:00+08:00|Test\n\t5\t3\tfile.py\n"
        analyzer = GitAnalyzer("/fake")
        commits = analyzer._parse_log_output(output)
        self.assertEqual(len(commits), 1)
        self.assertEqual(commits[0].insertions, 5)
        self.assertEqual(commits[0].deletions, 3)
        self.assertEqual(commits[0].files_changed, 1)

    def test_parse_binary_file(self) -> None:
        """测试解析二进制文件变更。/ Test parsing binary file changes."""
        output = "abc123|a|User|u@t.com|2024-01-01T12:00:00+08:00|Test\n\t-\t-\timage.png\n"
        analyzer = GitAnalyzer("/fake")
        commits = analyzer._parse_log_output(output)
        self.assertEqual(len(commits), 1)
        self.assertEqual(commits[0].insertions, 0)
        self.assertEqual(commits[0].deletions, 0)


if __name__ == "__main__":
    unittest.main()
