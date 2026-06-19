# Student Score Analysis Agent

This project is a single-purpose AI Agent experiment for local student score CSV analysis.

## Goal

The Agent uses DeepSeek function calling to request local tools. Python executes the tools, returns the results to DeepSeek, and the model generates the final structured analysis report.

## Project Structure

- `main.py`: command-line entry point.
- `src/agent/`: Agent orchestration logic.
- `src/tools/`: tool interfaces and implementations.
- `src/prompts/`: system prompt and output rules.
- `data/`: local sample CSV data.
- `tests/`: lightweight validation checks.
- `docs/`: design notes, screenshots, and report materials.
- `requirements.txt`: dependency list for DeepSeek API mode.

## Install Dependencies

Local fallback mode does not require third-party packages. DeepSeek mode requires the OpenAI-compatible SDK:

```bash
pip install -r requirements.txt
```

## Configure DeepSeek

Set your API key before running DeepSeek mode:

```bash
set DEEPSEEK_API_KEY=your_api_key_here
```

PowerShell example:

```powershell
$env:DEEPSEEK_API_KEY="your_api_key_here"
```

## DeepSeek Agent Run Command

```bash
python main.py --file data/scores.csv --task "分析全班成绩并找出薄弱科目"
```

The default mode is `deepseek`, which lets DeepSeek decide tool calls through function calling.

## Local Fallback Run Command

Use this command when you want to verify local tools without calling the remote API:

```bash
python main.py --mode local --file data/scores.csv --task "分析全班成绩并找出薄弱科目"
```

## Test Command

```bash
python -m unittest tests.test_stage1_interfaces
```

## Implemented Tools

- `load_csv_tool`: reads and validates local CSV score data.
- `analyze_score_tool`: calculates subject statistics, top students, failed counts, and weak subject.

## Agent Workflow

1. User provides a CSV file path and analysis task.
2. DeepSeek requests `load_csv_tool`.
3. Python executes CSV loading and returns structured data.
4. DeepSeek requests `analyze_score_tool`.
5. Python executes score analysis and returns statistics.
6. DeepSeek writes the final Chinese report based on tool results.
