from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any

import httpx


@dataclass(slots=True)
class OpenAICompatSettings:
    base_url: str
    model: str
    api_key: str = ""
    timeout: float = 60.0
    temperature: float = 0.2
    max_tokens: int = 1200

    @classmethod
    def from_env(cls) -> "OpenAICompatSettings":
        base_url = os.getenv("OPENAI_COMPAT_BASE_URL", "").strip().rstrip("/")
        model = os.getenv("OPENAI_COMPAT_MODEL", "").strip()

        if not base_url:
            raise ValueError("OPENAI_COMPAT_BASE_URL is not set.")
        if not model:
            raise ValueError("OPENAI_COMPAT_MODEL is not set.")

        return cls(
            base_url=base_url,
            model=model,
            api_key=os.getenv("OPENAI_COMPAT_API_KEY", "").strip(),
            timeout=float(os.getenv("OPENAI_COMPAT_TIMEOUT", "60")),
            temperature=float(os.getenv("OPENAI_COMPAT_TEMPERATURE", "0.2")),
            max_tokens=int(os.getenv("OPENAI_COMPAT_MAX_TOKENS", "1200")),
        )


class OpenAICompatClient:
    def __init__(self, settings: OpenAICompatSettings) -> None:
        self.settings = settings

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        headers = {"content-type": "application/json"}
        if self.settings.api_key:
            headers["authorization"] = f"Bearer {self.settings.api_key}"

        data: dict[str, Any] | None = None
        last_error: str | None = None
        request_variants = self._build_payload_variants(system_prompt, user_prompt)

        with httpx.Client(timeout=self.settings.timeout) as client:
            for endpoint in self._candidate_endpoints():
                for payload in request_variants:
                    response = client.post(endpoint, headers=headers, json=payload)

                    if response.status_code >= 400:
                        error_body = self._read_error_body(response)
                        last_error = f"HTTP {response.status_code}: {error_body}"

                        if response.status_code == 400 and "response_format" in error_body:
                            data = None
                            continue
                        if response.status_code == 400 and "model" in error_body.lower():
                            raise ValueError(
                                "LM Studio rejected the requested model. "
                                f"Configured model: {self.settings.model}. "
                                f"Server response: {error_body}"
                            )
                        if response.status_code == 404:
                            data = None
                            continue

                        response.raise_for_status()

                    data = response.json()

                    # Some local servers return a JSON error payload with HTTP 200
                    # when the OpenAI-compatible route is incorrect.
                    if data.get("choices"):
                        break

                    error = data.get("error")
                    if isinstance(error, str) and "Unexpected endpoint or method" in error:
                        last_error = error
                        data = None
                        continue

                    break
                if data is not None and data.get("choices"):
                    break

        if data is None:
            attempted = ", ".join(self._candidate_endpoints())
            detail = f" Last server error: {last_error}" if last_error else ""
            raise ValueError(
                "OpenAI-compatible response did not contain choices. "
                f"Attempted endpoints: {attempted}.{detail}"
            )

        content = self._extract_content(data)

        try:
            return json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(f"LLM response is not valid JSON: {content}") from exc

    @staticmethod
    def _extract_content(data: dict[str, Any]) -> str:
        choices = data.get("choices") or []
        if not choices:
            error = data.get("error")
            detail = f" Server error: {error}" if error else ""
            raise ValueError(f"OpenAI-compatible response did not contain choices.{detail}")

        message = choices[0].get("message") or {}
        content = message.get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("OpenAI-compatible response did not contain text content.")

        return content.strip()

    def _candidate_endpoints(self) -> list[str]:
        base_url = self.settings.base_url.rstrip("/")
        endpoints = [f"{base_url}/chat/completions"]
        if not base_url.endswith("/v1"):
            endpoints.append(f"{base_url}/v1/chat/completions")
        return endpoints

    def _build_payload_variants(self, system_prompt: str, user_prompt: str) -> list[dict[str, Any]]:
        base_payload = {
            "model": self.settings.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": self.settings.temperature,
            "max_tokens": self.settings.max_tokens,
        }
        return [
            {**base_payload, "response_format": {"type": "json_object"}},
            base_payload,
        ]

    @staticmethod
    def _read_error_body(response: httpx.Response) -> str:
        try:
            data = response.json()
        except ValueError:
            return response.text

        error = data.get("error")
        if isinstance(error, dict):
            message = error.get("message") or error.get("code") or str(error)
            return str(message)
        if error:
            return str(error)
        return str(data)
