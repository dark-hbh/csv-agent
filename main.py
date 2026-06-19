"""Command-line entry point for the student score analysis agent."""

from __future__ import annotations

import argparse
from typing import Any

from src.agent.deepseek_agent import DeepSeekStudentScoreAgent
from src.agent.student_score_agent import StudentScoreAgent


def build_parser() -> argparse.ArgumentParser:
    """Build command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Run the Student Score Analysis Agent."
    )
    parser.add_argument(
        "--file",
        default="data/scores.csv",
        help="Path to the local student score CSV file.",
    )
    parser.add_argument(
        "--task",
        default="分析全班成绩并找出薄弱科目",
        help="Student score analysis task.",
    )
    parser.add_argument(
        "--mode",
        choices=("deepseek", "local"),
        default="deepseek",
        help="Run with DeepSeek function calling or local fallback mode.",
    )
    parser.add_argument(
        "--model",
        default="deepseek-chat",
        help="DeepSeek model name used in deepseek mode.",
    )
    return parser


def print_result(result: dict[str, Any]) -> None:
    """Print a stable verification result."""
    print("=== Task Input ===")
    print(f"CSV File: {result['file_path']}")
    print(f"Task: {result['task']}")
    print()

    print("=== Tool Trace ===")
    for step in result["trace"]:
        print(step)
    print()

    print("=== Data Overview ===")
    load_result = result["load_result"]
    if not load_result:
        print("CSV loading was not started.")
    else:
        print(f"CSV Load Status: {load_result['status']}")
        print(f"CSV Load Message: {load_result['message']}")
    if load_result and load_result["status"] == "success":
        data = load_result["data"]
        print(f"Fields: {', '.join(data['fields'])}")
        print(f"Student Count: {data['row_count']}")
    print()

    print("=== Analysis Result ===")
    analysis_result = result["analysis_result"]
    if analysis_result:
        print(f"Analysis Status: {analysis_result['status']}")
        print(f"Analysis Message: {analysis_result['message']}")
        data = analysis_result.get("data", {})
        if "subject_statistics" in data:
            for subject, stats in data["subject_statistics"].items():
                print(
                    f"{subject}: avg={stats['average']}, max={stats['highest']}, min={stats['lowest']}"
                )
        if "weak_subject" in data:
            weak_subject = data["weak_subject"]
            print(
                f"Weak Subject: {weak_subject['name']} "
                f"(avg={weak_subject['average']}, failed={weak_subject['failed_count']})"
            )
    else:
        print("Analysis was not started because CSV loading failed.")
    print()

    print("=== Final Answer ===")
    print(result.get("final_answer") or result["message"])


def main() -> None:
    """Run the command-line agent."""
    parser = build_parser()
    args = parser.parse_args()
    if args.mode == "deepseek":
        agent = DeepSeekStudentScoreAgent(model=args.model)
    else:
        agent = StudentScoreAgent()
    result = agent.run(file_path=args.file, task=args.task)
    print_result(result)


if __name__ == "__main__":
    main()
