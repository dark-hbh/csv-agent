"""DeepSeek function-calling agent for student score analysis."""

from __future__ import annotations

import json
import os
from typing import Any

from src.tools.csv_loader import load_csv_tool
from src.tools.score_analyzer import analyze_score_tool


DEFAULT_MODEL = "deepseek-chat"


TOOL_SCHEMAS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "load_csv_tool",
            "description": "Read and validate a local student score CSV file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "Path to the local CSV file.",
                    }
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "analyze_score_tool",
            "description": "Analyze the student score records loaded from the CSV file.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task": {
                        "type": "string",
                        "description": "The user's score analysis task.",
                    }
                },
                "required": ["task"],
            },
        },
    },
]


class DeepSeekStudentScoreAgent:
    """Use DeepSeek to choose tools and Python code to execute them."""

    def __init__(self, model: str = DEFAULT_MODEL) -> None:
        self.model = model
        self.loaded_records: list[dict[str, str]] = []

    def run(self, file_path: str, task: str) -> dict[str, Any]:
        """Run the DeepSeek tool-calling workflow."""
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            return {
                "status": "error",
                "file_path": file_path,
                "task": task,
                "trace": ["[Agent] DEEPSEEK_API_KEY is not configured."],
                "load_result": None,
                "analysis_result": None,
                "final_answer": "",
                "message": "Set DEEPSEEK_API_KEY before running DeepSeek mode.",
            }

        try:
            from openai import OpenAI
        except ImportError:
            return {
                "status": "error",
                "file_path": file_path,
                "task": task,
                "trace": ["[Agent] Python package 'openai' is not installed."],
                "load_result": None,
                "analysis_result": None,
                "final_answer": "",
                "message": "Install dependencies with: pip install -r requirements.txt",
            }

        client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
        trace: list[str] = ["[Agent] Starting DeepSeek function-calling workflow."]
        load_result: dict[str, Any] | None = None
        analysis_result: dict[str, Any] | None = None

        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": self._load_system_prompt(),
            },
            {
                "role": "user",
                "content": (
                    f"CSV file path: {file_path}\n"
                    f"Analysis task: {task}\n"
                    "Call the available tools before writing the final report."
                ),
            },
        ]

        final_answer = ""
        for _ in range(4):
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                tools=TOOL_SCHEMAS,
                tool_choice="auto",
            )
            assistant_message = response.choices[0].message
            tool_calls = assistant_message.tool_calls or []

            messages.append(self._assistant_message_to_dict(assistant_message))

            if not tool_calls:
                final_answer = assistant_message.content or ""
                trace.append("[Agent] DeepSeek generated final answer.")
                break

            for tool_call in tool_calls:
                tool_name = tool_call.function.name
                arguments = json.loads(tool_call.function.arguments or "{}")
                trace.append(f"[Tool] DeepSeek requested {tool_name}.")
                tool_result = self._dispatch_tool(tool_name, arguments, file_path, task)

                if tool_name == "load_csv_tool":
                    load_result = tool_result
                if tool_name == "analyze_score_tool":
                    analysis_result = tool_result

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(tool_result, ensure_ascii=False),
                    }
                )

        if not final_answer:
            final_answer = "DeepSeek did not produce a final answer within the tool-call limit."
            trace.append("[Agent] Tool-call limit reached before final answer.")

        return {
            "status": "success" if final_answer else "error",
            "file_path": file_path,
            "task": task,
            "trace": trace,
            "load_result": load_result,
            "analysis_result": analysis_result,
            "final_answer": final_answer,
            "message": "DeepSeek workflow completed.",
        }

    def _dispatch_tool(
        self,
        tool_name: str,
        arguments: dict[str, Any],
        file_path: str,
        task: str,
    ) -> dict[str, Any]:
        if tool_name == "load_csv_tool":
            result = load_csv_tool(arguments.get("file_path", file_path))
            if result["status"] == "success":
                self.loaded_records = result["data"]["records"]
            return result

        if tool_name == "analyze_score_tool":
            return analyze_score_tool(
                records=self.loaded_records,
                task=arguments.get("task", task),
            )

        return {
            "status": "error",
            "data": {"tool_name": tool_name},
            "message": f"Unknown tool requested: {tool_name}",
        }

    def _load_system_prompt(self) -> str:
        prompt_path = os.path.join("src", "prompts", "system_prompt.md")
        try:
            with open(prompt_path, "r", encoding="utf-8") as prompt_file:
                return prompt_file.read()
        except OSError:
            return "You are a student score CSV analysis agent. Use tools before answering."

    def _assistant_message_to_dict(self, assistant_message: Any) -> dict[str, Any]:
        message: dict[str, Any] = {
            "role": "assistant",
            "content": assistant_message.content,
        }
        if assistant_message.tool_calls:
            message["tool_calls"] = [
                {
                    "id": tool_call.id,
                    "type": tool_call.type,
                    "function": {
                        "name": tool_call.function.name,
                        "arguments": tool_call.function.arguments,
                    },
                }
                for tool_call in assistant_message.tool_calls
            ]
        return message
