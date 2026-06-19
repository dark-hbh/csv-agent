"""Lightweight checks for first-stage tool interfaces."""

from __future__ import annotations

import os
import tempfile
import unittest

from src.tools.csv_loader import load_csv_tool
from src.tools.score_analyzer import analyze_score_tool


class Stage1InterfaceTests(unittest.TestCase):
    """Validate the first-stage CSV loading and analysis interfaces."""

    def test_load_csv_tool_success(self) -> None:
        result = load_csv_tool("data/scores.csv")
        self.assertEqual(result["status"], "success")
        self.assertGreaterEqual(result["data"]["row_count"], 10)
        self.assertIn("records", result["data"])

    def test_analyze_score_tool_interface(self) -> None:
        load_result = load_csv_tool("data/scores.csv")
        result = analyze_score_tool(
            records=load_result["data"]["records"],
            task="分析全班成绩并找出薄弱科目",
        )
        self.assertEqual(result["status"], "success")
        self.assertIn("subject_statistics", result["data"])
        self.assertIn("failed_counts", result["data"])
        self.assertIn("top_students", result["data"])
        self.assertIn("weak_subject", result["data"])

    def test_load_csv_tool_with_chinese_headers_and_tab_delimiter(self) -> None:
        content = (
            "姓名\t班级\t语文\t数学\t英语\t物理\t\n"
            "张三\t一班\t88\t92\t85\t90\t\n"
            "李四\t一班\t76\t\t80\t缺考\t\n"
            "王五\t二班\t95\t89\t93\t91\t\n"
        )
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            suffix=".csv",
            delete=False,
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

        try:
            load_result = load_csv_tool(temp_path)
            self.assertEqual(load_result["status"], "success")
            self.assertIn("物理", load_result["data"].get("score_columns", []))

            analysis_result = analyze_score_tool(
                records=load_result["data"]["records"],
                task="分析包含额外科目和缺失值的成绩表",
            )
            self.assertEqual(analysis_result["status"], "success")
            self.assertIn("物理", analysis_result["data"]["score_columns"])
            self.assertGreaterEqual(len(analysis_result["data"]["skipped_values"]), 2)
        finally:
            os.remove(temp_path)


if __name__ == "__main__":
    unittest.main()
