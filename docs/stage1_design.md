# Stage 1 and Stage 2 Design: Student Score Analysis Agent

## Scenario

This project builds a single-purpose AI Agent for local student score CSV analysis. The user provides a CSV file path and an analysis task. DeepSeek decides tool calls through function calling, while Python executes local tools and returns structured results.

## Tool List

### load_csv_tool

- Responsibility: Read and validate a local student score CSV file.
- Input: `file_path`.
- Output: `status`, `data`, `message`.
- Error cases: file not found, empty CSV, missing required columns, read failure.

### analyze_score_tool

- Responsibility: Analyze loaded student score records.
- Input: `records`, `task`.
- Output: `status`, `data`, `message`.
- Behavior: calculates averages, highest scores, lowest scores, top students, failed counts, and weak subject summary.

## Workflow

1. Receive `file_path` and `task`.
2. DeepSeek requests `load_csv_tool`.
3. Python executes `load_csv_tool`.
4. DeepSeek requests `analyze_score_tool`.
5. Python executes `analyze_score_tool` using loaded records.
6. DeepSeek writes the final report based on tool outputs.

## Acceptance Checklist

- Project skeleton exists.
- `data/scores.csv` contains 15 student records.
- Tool interfaces use `status`, `data`, and `message`.
- System prompt is stored in `src/prompts/system_prompt.md`.
- `main.py` can run DeepSeek function-calling mode.
- `main.py --mode local` can verify local tools without a remote API call.
