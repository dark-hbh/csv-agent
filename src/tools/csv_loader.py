"""CSV loading tool for the student score analysis agent."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any


COLUMN_ALIASES = {
    "姓名": "name",
    "学生姓名": "name",
    "名字": "name",
    "name": "name",
    "Name": "name",
    "班级": "class",
    "班": "class",
    "class": "class",
    "Class": "class",
    "语文": "chinese",
    "chinese": "chinese",
    "Chinese": "chinese",
    "数学": "math",
    "math": "math",
    "Math": "math",
    "英语": "english",
    "english": "english",
    "English": "english",
}

IDENTITY_COLUMNS = {"name", "class"}


def load_csv_tool(file_path: str) -> dict[str, Any]:
    """Read a local score CSV file and return a stable tool response."""
    path = Path(file_path)
    if not path.exists():
        return {
            "status": "error",
            "data": {},
            "message": f"CSV file does not exist: {file_path}",
        }

    if not path.is_file():
        return {
            "status": "error",
            "data": {},
            "message": f"CSV path is not a file: {file_path}",
        }

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as csv_file:
            sample = csv_file.read(2048)
            csv_file.seek(0)
            dialect = _detect_dialect(sample)
            reader = csv.DictReader(csv_file, dialect=dialect)
            raw_fieldnames = reader.fieldnames or []
            fieldnames = _normalize_fieldnames(raw_fieldnames)
            raw_records = list(reader)
    except OSError as exc:
        return {
            "status": "error",
            "data": {},
            "message": f"Failed to read CSV file: {exc}",
        }

    if not fieldnames:
        return {
            "status": "error",
            "data": {"fields": [], "row_count": 0, "records": []},
            "message": "CSV file is empty or missing a header row.",
        }

    records = [_normalize_record(record) for record in raw_records]
    records = [record for record in records if any(record.values())]
    score_columns = _detect_score_columns(fieldnames)

    missing_columns = sorted(IDENTITY_COLUMNS.difference(fieldnames))
    if missing_columns:
        return {
            "status": "error",
            "data": {
                "fields": fieldnames,
                "row_count": len(records),
                "records": records,
                "missing_columns": missing_columns,
                "score_columns": score_columns,
            },
            "message": f"CSV file is missing required columns: {', '.join(missing_columns)}",
        }

    if not score_columns:
        return {
            "status": "error",
            "data": {
                "fields": fieldnames,
                "row_count": len(records),
                "records": records,
                "score_columns": [],
            },
            "message": "CSV file does not contain any score columns.",
        }

    if not records:
        return {
            "status": "error",
            "data": {"fields": fieldnames, "row_count": 0, "records": []},
            "message": "CSV file has a header row but no student records.",
        }

    return {
        "status": "success",
        "data": {
            "fields": fieldnames,
            "row_count": len(records),
            "preview": records[:3],
            "records": records,
            "score_columns": score_columns,
        },
        "message": f"Loaded {len(records)} student records from {file_path}.",
    }


def _detect_dialect(sample: str) -> csv.Dialect:
    """Detect CSV delimiter and fall back to comma-separated format."""
    try:
        return csv.Sniffer().sniff(sample, delimiters=",\t;")
    except csv.Error:
        return csv.excel


def _normalize_fieldnames(fieldnames: list[str]) -> list[str]:
    """Normalize headers, map Chinese aliases, and remove blank columns."""
    normalized_fields: list[str] = []
    for fieldname in fieldnames:
        normalized = _normalize_fieldname(fieldname)
        if normalized:
            normalized_fields.append(normalized)
    return normalized_fields


def _normalize_record(record: dict[str, str | None]) -> dict[str, str]:
    """Normalize one CSV row by cleaning keys, values, and blank columns."""
    normalized_record: dict[str, str] = {}
    for key, value in record.items():
        normalized_key = _normalize_fieldname(key)
        if not normalized_key:
            continue
        normalized_record[normalized_key] = value.strip() if value else ""
    return normalized_record


def _normalize_fieldname(fieldname: str | None) -> str:
    if not fieldname:
        return ""
    stripped = fieldname.strip()
    if not stripped:
        return ""
    return COLUMN_ALIASES.get(stripped, stripped)


def _detect_score_columns(fieldnames: list[str]) -> list[str]:
    """Treat all non-identity columns as score columns."""
    return [
        fieldname
        for fieldname in fieldnames
        if fieldname not in IDENTITY_COLUMNS
    ]
