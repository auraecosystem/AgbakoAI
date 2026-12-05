"""Typed contracts for model providers; implementations remain pluggable."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass(frozen=True)
class ModelRequest:
    model_id: str
    input: Any
    parameters: dict[str, Any] = field(default_factory=dict)
    request_id: str | None = None


@dataclass(frozen=True)
class ModelResponse:
    model_id: str
    output: Any
    usage: dict[str, int | float] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)


class ModelProvider(Protocol):
    """An asynchronous model execution backend."""

    async def generate(self, request: ModelRequest) -> ModelResponse:
        """Execute a model request and return a normalized response."""
