"""Development shim for the src-based cloud_dev_agent package."""

from __future__ import annotations

from pathlib import Path


__path__ = [str(Path(__file__).resolve().parent.parent / "src" / "cloud_dev_agent")]

from .services.orchestrator import CloudDevAgent

__all__ = ["CloudDevAgent"]
