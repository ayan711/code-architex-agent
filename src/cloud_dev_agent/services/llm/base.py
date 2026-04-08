"""Shared interfaces for structured-output LLM clients."""

from __future__ import annotations

from typing import Any, Protocol


class StructuredLLMClient(Protocol):
    """Protocol for providers that can produce schema-constrained JSON."""

    def generate_json(
        self,
        *,
        model: str,
        system_instruction: str,
        prompt: str,
        response_schema: dict[str, object],
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        """Generate a JSON object that matches the supplied schema."""
