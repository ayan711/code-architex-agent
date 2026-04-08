"""Minimal OpenAI structured-output client."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib import error, request


class OpenAIClient:
    """Small REST client for OpenAI structured JSON generation."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1",
        timeout_seconds: int = 30,
    ) -> None:
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def generate_json(
        self,
        *,
        model: str,
        system_instruction: str,
        prompt: str,
        response_schema: dict[str, object],
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        if not self.api_key:
            raise ValueError("OpenAI API key is not configured.")

        payload = {
            "model": model,
            "messages": [
                {
                    "role": "system",
                    "content": system_instruction,
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            "temperature": temperature,
            "response_format": {
                "type": "json_schema",
                "json_schema": {
                    "name": "normalized_requirement",
                    "strict": True,
                    "schema": response_schema,
                },
            },
        }
        response = self._post_json(payload=payload)
        text = self._extract_text(response)
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("OpenAI response did not contain a JSON object.")
        return parsed

    def _post_json(self, *, payload: dict[str, object]) -> dict[str, Any]:
        url = f"{self.base_url}/chat/completions"
        body = json.dumps(payload).encode("utf-8")
        http_request = request.Request(
            url=url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key or ''}",
            },
        )
        try:
            with request.urlopen(http_request, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except error.HTTPError as exc:
            details = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"OpenAI API request failed with HTTP {exc.code}: {details}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"OpenAI API request failed: {exc.reason}") from exc

        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("OpenAI API response was not a JSON object.")
        return data

    def _extract_text(self, response_payload: dict[str, Any]) -> str:
        choices = response_payload.get("choices")
        if not isinstance(choices, list) or not choices:
            raise ValueError("OpenAI API response did not contain choices.")

        choice = choices[0]
        if not isinstance(choice, dict):
            raise ValueError("OpenAI API choice had an unexpected shape.")

        message = choice.get("message")
        if not isinstance(message, dict):
            raise ValueError("OpenAI API response did not include a message.")

        content = message.get("content")
        if not isinstance(content, str) or not content.strip():
            raise ValueError("OpenAI API message content was empty.")
        return content.strip()
