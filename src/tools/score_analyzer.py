"""Score analysis tool for the student score analysis agent."""

from __future__ import annotations

from typing import Any


IDENTITY_COLUMNS = {"name", "class"}


def analyze_score_tool(records: list[dict[str, str]], task: str) -> dict[str, Any]:
    """Analyze student score records and return a stable tool response."""
    if not records:
        return {
            "status": "error",
            "data": {},
            "message": "No student records were provided for analysis.",
        }

    score_columns = _detect_score_columns(records[0])
    if not score_columns:
        return {
            "status": "error",
            "data": {"score_columns": []},
            "message": "No score columns were found for analysis.",
        }

    parsed_records: list[dict[str, Any]] = []
    skipped_values: list[dict[str, Any]] = []
    for row_index, record in enumerate(records, start=1):
        parsed_record: dict[str, Any] = {
            "name": record.get("name", ""),
            "class": record.get("class", ""),
            "scores": {},
        }
        total_score = 0.0
        valid_score_count = 0
        for column in score_columns:
            raw_value = record.get(column, "")
            if raw_value == "":
                skipped_values.append(
                    {
                        "row_index": row_index,
                        "student": parsed_record["name"],
                        "column": column,
                        "reason": "missing",
                    }
                )
                continue
            try:
                score = float(raw_value)
            except (TypeError, ValueError):
                skipped_values.append(
                    {
                        "row_index": row_index,
                        "student": parsed_record["name"],
                        "column": column,
                        "value": raw_value,
                        "reason": "invalid_number",
                    }
                )
                continue
            parsed_record["scores"][column] = score
            total_score += score
            valid_score_count += 1
        parsed_record["total"] = total_score
        parsed_record["valid_score_count"] = valid_score_count
        parsed_records.append(parsed_record)

    subject_statistics: dict[str, dict[str, Any]] = {}
    failed_counts: dict[str, int] = {}
    for column in score_columns:
        scores = [
            record["scores"][column]
            for record in parsed_records
            if column in record["scores"]
        ]
        if not scores:
            subject_statistics[column] = {
                "average": None,
                "highest": None,
                "lowest": None,
                "valid_count": 0,
            }
            failed_counts[column] = 0
            continue
        subject_statistics[column] = {
            "average": round(sum(scores) / len(scores), 2),
            "highest": max(scores),
            "lowest": min(scores),
            "valid_count": len(scores),
        }
        failed_counts[column] = sum(1 for score in scores if score < 60)

    ranked_students = sorted(
        parsed_records,
        key=lambda record: record["total"],
        reverse=True,
    )
    top_students = [
        {
            "rank": index,
            "name": record["name"],
            "class": record["class"],
            "total": record["total"],
        }
        for index, record in enumerate(ranked_students[:3], start=1)
    ]

    analyzable_columns = [
        column
        for column in score_columns
        if subject_statistics[column]["average"] is not None
    ]
    if not analyzable_columns:
        return {
            "status": "error",
            "data": {"score_columns": score_columns, "skipped_values": skipped_values},
            "message": "No valid numeric score values were found for analysis.",
        }

    weak_subject = min(
        analyzable_columns,
        key=lambda column: (
            subject_statistics[column]["average"],
            -failed_counts[column],
        ),
    )

    return {
        "status": "success",
        "data": {
            "record_count": len(records),
            "score_columns": score_columns,
            "task": task,
            "subject_statistics": subject_statistics,
            "failed_counts": failed_counts,
            "top_students": top_students,
            "weak_subject": {
                "name": weak_subject,
                "average": subject_statistics[weak_subject]["average"],
                "failed_count": failed_counts[weak_subject],
            },
            "skipped_values": skipped_values,
        },
        "message": "Score analysis completed successfully.",
    }


def _detect_score_columns(record: dict[str, str]) -> list[str]:
    """Treat all non-identity fields as candidate score columns."""
    return [
        column
        for column in record
        if column not in IDENTITY_COLUMNS
    ]
