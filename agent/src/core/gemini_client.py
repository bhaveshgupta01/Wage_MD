"""Gemini client — native function calling for agent loops, JSON output for normalization.

2.5 Pro for normalization (classification accuracy); 2.5 Flash for agent loops + reports.
Every call is wrapped in a `gemini.call` Lapdog span (model + token counts). We pass tools
as FunctionDeclarations (not Python callables) so the SDK returns the chosen tool calls
without executing them — the agent loop in agent_loop.py drives execution itself.
"""
from __future__ import annotations

import json
from typing import Any

from google import genai
from google.genai import types

from .config import settings
from .lapdog_setup import span

ToolSpec = dict[str, Any]  # {"name", "description", "parameters": <json-schema dict>}


class GeminiClient:
    def __init__(self, api_key: str | None = None):
        self._client = genai.Client(api_key=api_key or settings.gemini_api_key)

    # --- tool / message construction ---
    @staticmethod
    def build_tools(tool_specs: list[ToolSpec]) -> list[types.Tool]:
        decls = []
        for t in tool_specs:
            kwargs: dict[str, Any] = {"name": t["name"], "description": t.get("description", "")}
            if t.get("parameters"):
                kwargs["parameters"] = t["parameters"]  # pydantic coerces the dict into a Schema
            decls.append(types.FunctionDeclaration(**kwargs))
        return [types.Tool(function_declarations=decls)]

    @staticmethod
    def user_content(text: str) -> types.Content:
        return types.Content(role="user", parts=[types.Part.from_text(text=text)])

    @staticmethod
    def function_response_content(name: str, result: Any) -> types.Content:
        payload = result if isinstance(result, dict) else {"result": result}
        return types.Content(
            role="user", parts=[types.Part.from_function_response(name=name, response=payload)]
        )

    # --- response helpers ---
    @staticmethod
    def function_calls(resp: Any) -> list[tuple[str, dict[str, Any]]]:
        calls = getattr(resp, "function_calls", None) or []
        return [(c.name, dict(c.args or {})) for c in calls]

    @staticmethod
    def model_content(resp: Any) -> types.Content | None:
        cands = getattr(resp, "candidates", None) or []
        return cands[0].content if cands else None

    @staticmethod
    def text_of(resp: Any) -> str:
        try:
            return (resp.text or "").strip()
        except Exception:
            return ""

    # --- the call ---
    def generate(
        self,
        *,
        model: str,
        contents: list[types.Content],
        system_instruction: str | None = None,
        tools: list[types.Tool] | None = None,
        temperature: float = 0.0,
        response_json: bool = False,
    ) -> Any:
        cfg: dict[str, Any] = {"temperature": temperature}
        if system_instruction:
            cfg["system_instruction"] = system_instruction
        if tools:
            cfg["tools"] = tools
        if response_json:
            cfg["response_mime_type"] = "application/json"
        config = types.GenerateContentConfig(**cfg)

        n_tools = len(tools[0].function_declarations) if tools else 0
        with span("gemini.call", model=model, tools=n_tools, json=response_json) as s:
            resp = self._client.models.generate_content(
                model=model, contents=contents, config=config
            )
            um = getattr(resp, "usage_metadata", None)
            if um is not None:
                s.set_tag("prompt_tokens", getattr(um, "prompt_token_count", None))
                s.set_tag("completion_tokens", getattr(um, "candidates_token_count", None))
                s.set_tag("total_tokens", getattr(um, "total_token_count", None))
            return resp

    def generate_json(
        self, *, prompt: str, system_instruction: str | None = None, model: str | None = None
    ) -> Any:
        """One-shot JSON generation (used by title normalization). Returns parsed JSON."""
        resp = self.generate(
            model=model or settings.gemini_model_pro,
            contents=[self.user_content(prompt)],
            system_instruction=system_instruction,
            response_json=True,
        )
        raw = self.text_of(resp)
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            # tolerate fenced or trailing text
            start, end = raw.find("{"), raw.rfind("}")
            if start != -1 and end != -1:
                return json.loads(raw[start : end + 1])
            raise


_client: GeminiClient | None = None


def get_gemini() -> GeminiClient:
    global _client
    if _client is None:
        _client = GeminiClient()
    return _client
