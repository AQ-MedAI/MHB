"""Small OpenAI-compatible chat client wrapper."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from typing import Any

from openai import OpenAI


@dataclass
class ChatConfig:
    model: str
    api_key: str | None = None
    base_url: str | None = None
    temperature: float = 0.0
    max_tokens: int | None = None


def config_from_args(model: str, base_url: str | None, api_key_env: str, temperature: float, max_tokens: int | None) -> ChatConfig:
    return ChatConfig(
        model=model,
        api_key=os.getenv(api_key_env),
        base_url=base_url or os.getenv("OPENAI_BASE_URL"),
        temperature=temperature,
        max_tokens=max_tokens,
    )


class ChatClient:
    def __init__(self, config: ChatConfig):
        if not config.api_key:
            raise RuntimeError("Missing API key. Set the requested environment variable before running.")
        self.config = config
        self.client = OpenAI(api_key=config.api_key, base_url=config.base_url)

    def complete(self, messages: list[dict[str, str]], json_mode: bool = False) -> str:
        kwargs: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
        }
        if self.config.max_tokens:
            kwargs["max_tokens"] = self.config.max_tokens
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}
        response = self.client.chat.completions.create(**kwargs)
        return response.choices[0].message.content or ""


def extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        matches = re.findall(r"\{.*\}", text, flags=re.DOTALL)
        if not matches:
            raise
        return json.loads(matches[-1])

