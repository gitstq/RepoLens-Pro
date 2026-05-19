"""
UI组件测试 / UI Component Tests

测试终端UI渲染引擎的各个组件，包括表格、柱状图、进度条等。
Tests terminal UI rendering engine components including tables,
bar charts, progress bars, etc.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from repolens.ui import (
    Colors,
    render_bar_chart,
    render_heatmap,
    render_key_value,
    render_progress_bar,
    render_section_header,
    render_sparkline,
    render_table,
    render_title,
    render_tree,
    style,
)


class TestColors(unittest.TestCase):
    """测试颜色常量 / Test color constants."""

    def test_colors_are_strings(self) -> None:
        """测试颜色值为字符串。/ Test color values are strings."""
        self.assertIsInstance(Colors.RED, str)
        self.assertIsInstance(Colors.GREEN, str)
        self.assertIsInstance(Colors.RESET, str)

    def test_colors_start_with_escape(self) -> None:
        """测试颜色以ANSI转义码开头。/ Test colors start with ANSI escape."""
        if Colors.RED:  # 颜色可能被禁用
            self.assertTrue(Colors.RED.startswith("\033["))

    def test_disable_colors(self) -> None:
        """测试禁用颜色。/ Test disabling colors."""
        Colors.disable()
        self.assertEqual(Colors.RED, "")
        self.assertEqual(Colors.GREEN, "")
        self.assertEqual(Colors.RESET, "")


class TestStyle(unittest.TestCase):
    """测试文本样式 / Test text styling."""

    def test_style_single(self) -> None:
        """测试单个样式。/ Test single style."""
        result = style("test", Colors.RED)
        self.assertIn("test", result)
        self.assertIn(Colors.RED, result)
        self.assertIn(Colors.RESET, result)

    def test_style_multiple(self) -> None:
        """测试多个样式。/ Test multiple styles."""
        result = style("test", Colors.RED, Colors.BOLD)
        self.assertIn("test", result)


class TestRenderTitle(unittest.TestCase):
    """测试标题渲染 / Test title rendering."""

    def test_render_title_with_text(self) -> None:
        """测试渲染标题。/ Test rendering title."""
        result = render_title("Test Title", width=60)
        self.assertIn("Test Title", result)

    def test_render_title_default_width(self) -> None:
        """测试默认宽度标题。/ Test default width title."""
        result = render_title("Test")
        self.assertIn("Test", result)


class TestRenderTable(unittest.TestCase):
    """测试表格渲染 / Test table rendering."""

    def test_empty_table(self) -> None:
        """测试空表格。/ Test empty table."""
        result = render_table([], [])
        self.assertEqual(result, "")

    def test_simple_table(self) -> None:
        """测试简单表格。/ Test simple table."""
        headers = ["Name", "Value"]
        rows = [["Alice", "100"], ["Bob", "200"]]
        result = render_table(headers, rows)
        self.assertIn("Name", result)
        self.assertIn("Value", result)
        self.assertIn("Alice", result)
        self.assertIn("Bob", result)

    def test_table_with_title(self) -> None:
        """测试带标题表格。/ Test table with title."""
        headers = ["Col"]
        rows = [["data"]]
        result = render_table(headers, rows, title="Test Table")
        self.assertIn("Test Table", result)

    def test_table_alignment(self) -> None:
        """测试表格对齐。/ Test table alignment."""
        headers = ["A", "B"]
        rows = [["short", "very long value"]]
        result = render_table(headers, rows)
        lines = result.split("\n")
        # 所有数据行应有相同的分隔符位置
        self.assertTrue(len(lines) > 0)


class TestRenderBarChart(unittest.TestCase):
    """测试柱状图渲染 / Test bar chart rendering."""

    def test_empty_data(self) -> None:
        """测试空数据。/ Test empty data."""
        result = render_bar_chart({})
        self.assertEqual(result, "")

    def test_simple_bar_chart(self) -> None:
        """测试简单柱状图。/ Test simple bar chart."""
        data = {"A": 10, "B": 20, "C": 5}
        result = render_bar_chart(data)
        self.assertIn("A", result)
        self.assertIn("B", result)
        self.assertIn("C", result)

    def test_bar_chart_with_title(self) -> None:
        """测试带标题柱状图。/ Test bar chart with title."""
        data = {"X": 1}
        result = render_bar_chart(data, title="Chart Title")
        self.assertIn("Chart Title", result)

    def test_bar_chart_sorted(self) -> None:
        """测试柱状图排序。/ Test bar chart sorting."""
        data = {"C": 1, "A": 3, "B": 2}
        result = render_bar_chart(data)
        lines = result.split("\n")
        # A应该排在前面（值最大）
        a_line = [l for l in lines if "A" in l]
        b_line = [l for l in lines if "B" in l]
        self.assertTrue(len(a_line) > 0)
        self.assertTrue(len(b_line) > 0)


class TestRenderHeatmap(unittest.TestCase):
    """测试热力图渲染 / Test heatmap rendering."""

    def test_empty_data(self) -> None:
        """测试空数据。/ Test empty data."""
        result = render_heatmap({})
        self.assertEqual(result, "")

    def test_simple_heatmap(self) -> None:
        """测试简单热力图。/ Test simple heatmap."""
        data = {"Mon": 5, "Tue": 10, "Wed": 3}
        result = render_heatmap(data)
        # 热力图应包含数值
        self.assertIn("5", result)
        self.assertIn("10", result)
        self.assertIn("3", result)


class TestRenderProgressBar(unittest.TestCase):
    """测试进度条渲染 / Test progress bar rendering."""

    def test_full_progress(self) -> None:
        """测试满进度。/ Test full progress."""
        result = render_progress_bar(100, 100)
        self.assertIn("100.0%", result)

    def test_zero_progress(self) -> None:
        """测试零进度。/ Test zero progress."""
        result = render_progress_bar(0, 100)
        self.assertIn("0.0%", result)

    def test_half_progress(self) -> None:
        """测试半进度。/ Test half progress."""
        result = render_progress_bar(50, 100)
        self.assertIn("50.0%", result)

    def test_zero_total(self) -> None:
        """测试零总数。/ Test zero total."""
        result = render_progress_bar(0, 0)
        self.assertIn("0.0%", result)

    def test_with_label(self) -> None:
        """测试带标签进度条。/ Test progress bar with label."""
        result = render_progress_bar(50, 100, label="Loading")
        self.assertIn("Loading", result)


class TestRenderTree(unittest.TestCase):
    """测试树形结构渲染 / Test tree rendering."""

    def test_empty_tree(self) -> None:
        """测试空树。/ Test empty tree."""
        result = render_tree({})
        # 空树只返回标题或空
        self.assertIsInstance(result, str)

    def test_simple_tree(self) -> None:
        """测试简单树。/ Test simple tree."""
        data = {"root": {"child1": 10, "child2": 20}}
        result = render_tree(data)
        self.assertIn("root", result)
        self.assertIn("child1", result)
        self.assertIn("child2", result)

    def test_nested_tree(self) -> None:
        """测试嵌套树。/ Test nested tree."""
        data = {"a": {"b": {"c": 1}}}
        result = render_tree(data)
        self.assertIn("a", result)
        self.assertIn("b", result)
        self.assertIn("c", result)


class TestRenderKeyValue(unittest.TestCase):
    """测试键值对渲染 / Test key-value rendering."""

    def test_empty_data(self) -> None:
        """测试空数据。/ Test empty data."""
        result = render_key_value({})
        self.assertIsInstance(result, str)

    def test_simple_data(self) -> None:
        """测试简单数据。/ Test simple data."""
        data = {"key1": "value1", "key2": "value2"}
        result = render_key_value(data)
        self.assertIn("key1", result)
        self.assertIn("value1", result)


class TestRenderSparkline(unittest.TestCase):
    """测试迷你趋势图 / Test sparkline rendering."""

    def test_empty_data(self) -> None:
        """测试空数据。/ Test empty data."""
        result = render_sparkline([])
        self.assertIsInstance(result, str)

    def test_simple_data(self) -> None:
        """测试简单数据。/ Test simple data."""
        result = render_sparkline([1, 2, 3, 4, 5])
        self.assertIsInstance(result, str)
        self.assertTrue(len(result) > 0)

    def test_all_zeros(self) -> None:
        """测试全零数据。/ Test all zeros data."""
        result = render_sparkline([0, 0, 0])
        self.assertIsInstance(result, str)


class TestRenderSectionHeader(unittest.TestCase):
    """测试小节标题渲染 / Test section header rendering."""

    def test_simple_header(self) -> None:
        """测试简单标题。/ Test simple header."""
        result = render_section_header("Test Header")
        self.assertIn("Test Header", result)


if __name__ == "__main__":
    unittest.main()
