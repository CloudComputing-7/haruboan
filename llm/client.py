from __future__ import annotations

import json
import os
from dataclasses import dataclass

import httpx


ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"


@dataclass(slots=True)
class AnthropicSettings:
    api_key: str
    model: str = "claude-sonnet-4-5"
    max_tokens: int = 900
    timeout: float = 30.0
    temperature: float = 0.2

    @classmethod
    def from_env(cls) -> "AnthropicSettings":
        api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set.")

        model = os.getenv("ANTHROPIC_MODEL", cls.model)
        max_tokens = int(os.getenv("ANTHROPIC_MAX_TOKENS", str(cls.max_tokens)))
        timeout = float(os.getenv("ANTHROPIC_TIMEOUT", str(cls.timeout)))
        temperature = float(os.getenv("ANTHROPIC_TEMPERATURE", str(cls.temperature)))

        return cls(
            api_key=api_key,
            model=model,
            max_tokens=max_tokens,
            timeout=timeout,
            temperature=temperature,
        )


class AnthropicMessagesClient:
    def __init__(self, settings: AnthropicSettings) -> None:
        self.settings = settings

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict:
        headers = {
            "x-api-key": self.settings.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": self.settings.model,
            "max_tokens": self.settings.max_tokens,
            "temperature": self.settings.temperature,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_prompt}],
        }

        with httpx.Client(timeout=self.settings.timeout) as client:
            response = client.post(ANTHROPIC_API_URL, headers=headers, json=payload)
            response.raise_for_status()

        data = response.json()
        text = self._extract_text(data)

        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f"LLM response is not valid JSON: {text}") from exc

    @staticmethod
    def _extract_text(data: dict) -> str:
        blocks = data.get("content", [])
        texts = []
        for block in blocks:
            if block.get("type") == "text":
                texts.append(block.get("text", ""))

        if not texts:
            raise ValueError("Anthropic response did not contain text content.")

        return "".join(texts).strip()
