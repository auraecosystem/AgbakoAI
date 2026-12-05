"""Explicit, async-safe task registry for AgbakoAI."""
from __future__ import annotations

import inspect
from typing import Any, Callable

from .errors import IndustryNotSupported, TaskNotSupported

TaskHandler = Callable[[dict[str, Any]], Any]


def ai_task(handler: TaskHandler) -> TaskHandler:
    """Mark a module method as an externally invocable task."""
    handler.__agbakoai_task__ = True
    return handler


class AgentModule:
    """Base class that exposes only methods explicitly marked with ai_task."""

    def __init__(self) -> None:
        self._tasks: dict[str, TaskHandler] = {}
        for name in dir(self):
            handler = getattr(self, name)
            if getattr(handler, "__agbakoai_task__", False):
                self._tasks[name] = handler

    @property
    def tasks(self) -> tuple[str, ...]:
        return tuple(sorted(self._tasks))

    async def run_task(self, task: str, payload: dict[str, Any]) -> Any:
        handler = self._tasks.get(task)
        if handler is None:
            raise TaskNotSupported(f"Task {task!r} is not registered.")
        result = handler(payload)
        if inspect.isawaitable(result):
            return await result
        return result


class TaskRegistry:
    """In-memory registry; modules are registered explicitly, never auto-imported."""

    def __init__(self) -> None:
        self._modules: dict[str, AgentModule] = {}

    def register(self, industry: str, module: AgentModule) -> None:
        key = industry.strip().lower()
        if not key or not key.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Industry names must be non-empty identifiers.")
        if key in self._modules:
            raise ValueError(f"Industry {key!r} is already registered.")
        self._modules[key] = module

    def industries(self) -> tuple[str, ...]:
        return tuple(sorted(self._modules))

    async def run(self, industry: str, task: str, payload: dict[str, Any]) -> Any:
        key = industry.strip().lower()
        module = self._modules.get(key)
        if module is None:
            raise IndustryNotSupported(f"Industry {key!r} is not registered.")
        return await module.run_task(task, payload)
