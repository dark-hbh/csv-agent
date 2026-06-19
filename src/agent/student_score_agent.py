"""Rule-based fallback agent for the student score analysis project."""

from __future__ import annotations

from typing import Any

from src.tools.csv_loader import load_csv_tool
from src.tools.score_analyzer import analyze_score_tool


class StudentScoreAgent:
    """Coordinate CSV loading and score analysis tools without remote API."""

    def run(self, file_path: str, task: str) -> dict[str, Any]:
        """Run the local tool workflow and return a structured result."""
        trace: list[str] = []
        trace.append("[Agent] Received task.")

        trace.append("[Tool] Calling load_csv_tool.")
        load_result = load_csv_tool(file_path)
        if load_result["status"] != "success":
            trace.append("[Agent] CSV loading failed. Stop workflow.")
            return {
                "status": "error",
                "file_path": file_path,
                "task": task,
                "trace": trace,
                "load_result": load_result,
                "analysis_result": None,
                "message": load_result["message"],
            }

        trace.append("[Tool] Calling analyze_score_tool.")
        records = load_result["data"]["records"]
        analysis_result = analyze_score_tool(records=records, task=task)

        trace.append("[Agent] Generated local analysis report.")
        return {
            "status": analysis_result["status"],
            "file_path": file_path,
            "task": task,
            "trace": trace,
            "load_result": load_result,
            "analysis_result": analysis_result,
            "final_answer": self._build_local_answer(load_result, analysis_result),
            "message": analysis_result["message"],
        }

    def _build_local_answer(
        self,
        load_result: dict[str, Any],
        analysis_result: dict[str, Any],
    ) -> str:
        if analysis_result["status"] != "success":
            return analysis_result["message"]

        data = analysis_result["data"]
        overview = load_result["data"]
        lines = [
            "学生成绩分析报告",
            f"数据概况：共 {overview['row_count']} 名学生，字段包括 {', '.join(overview['fields'])}。",
            "各科统计：",
        ]
        for subject, stats in data["subject_statistics"].items():
            if stats["average"] is None:
                lines.append(f"- {subject}: 无有效成绩，已跳过统计")
                continue
            lines.append(
                f"- {subject}: 平均分 {stats['average']}, 最高分 {stats['highest']}, 最低分 {stats['lowest']}"
            )

        lines.append("总分前三名：")
        for student in data["top_students"]:
            lines.append(
                f"- 第 {student['rank']} 名：{student['name']}，总分 {student['total']}"
            )

        lines.append("不及格人数：")
        for subject, count in data["failed_counts"].items():
            lines.append(f"- {subject}: {count} 人")

        weak_subject = data["weak_subject"]
        lines.append(
            f"薄弱科目：{weak_subject['name']}，平均分 {weak_subject['average']}，不及格人数 {weak_subject['failed_count']}。"
        )
        return "\n".join(lines)
