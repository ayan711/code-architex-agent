"""Minimal Gemini API client using the REST generateContent endpoint."""

from __future__ import annotations

import json
import os
from typing import Any
from urllib import error, request


class GeminiClient:
    """Small REST client for Gemini structured generation."""

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
        timeout_seconds: int = 30,
    ) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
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
            raise ValueError("Gemini API key is not configured.")

        payload = {
            "systemInstruction": {
                "parts": [
                    {
                        "text": system_instruction,
                    }
                ]
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {
                            "text": prompt,
                        }
                    ],
                }
            ],
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json",
                "responseSchema": response_schema,
            },
        }
        response = self._post_json(model=model, payload=payload)
        text = self._extract_text(response)
        parsed = json.loads(text)
        if not isinstance(parsed, dict):
            raise ValueError("Gemini response did not contain a JSON object.")
        return parsed

    def _post_json(self, *, model: str, payload: dict[str, object]) -> dict[str, Any]:
        url = f"{self.base_url}/models/{model}:generateContent"
        body = json.dumps(payload).encode("utf-8")
        http_request = request.Request(
            url=url,
            data=body,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": self.api_key or "",
            },
        )
        try:
            with request.urlopen(http_request, timeout=self.timeout_seconds) as response:
                raw = response.read().decode("utf-8")
        except error.HTTPError as exc:
            details = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"Gemini API request failed with HTTP {exc.code}: {details}") from exc
        except error.URLError as exc:
            raise RuntimeError(f"Gemini API request failed: {exc.reason}") from exc

        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("Gemini API response was not a JSON object.")
        return data

    def _extract_text(self, response_payload: dict[str, Any]) -> str:
        candidates = response_payload.get("candidates")
        if not isinstance(candidates, list) or not candidates:
            raise ValueError("Gemini API response did not contain candidates.")

        candidate = candidates[0]
        if not isinstance(candidate, dict):
            raise ValueError("Gemini API candidate had an unexpected shape.")

        content = candidate.get("content")
        if not isinstance(content, dict):
            raise ValueError("Gemini API response did not include content.")

        parts = content.get("parts")
        if not isinstance(parts, list):
            raise ValueError("Gemini API content did not include parts.")

        chunks: list[str] = []
        for part in parts:
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                chunks.append(part["text"])

        text = "".join(chunks).strip()
        if not text:
            raise ValueError("Gemini API content was empty.")
        return text
