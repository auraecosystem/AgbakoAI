"""Explicit provider registry with no implicit network or model loading."""
from __future__ import annotations

from .contracts import ModelProvider, ModelRequest, ModelResponse


class ProviderNotRegisteredError(LookupError):
    """Raised when a provider identifier is not registered."""


class ProviderRegistry:
    """Maps trusted provider identifiers to injected provider implementations."""

    def __init__(self) -> None:
        self._providers: dict[str, ModelProvider] = {}

    def register(self, provider_id: str, provider: ModelProvider) -> None:
        key = provider_id.strip().lower()
        if not key or not key.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Provider identifiers must be non-empty identifiers.")
        if key in self._providers:
            raise ValueError(f"Provider {key!r} is already registered.")
        self._providers[key] = provider

    def provider_ids(self) -> tuple[str, ...]:
        return tuple(sorted(self._providers))

    async def generate(
        self, provider_id: str, request: ModelRequest
    ) -> ModelResponse:
        key = provider_id.strip().lower()
        provider = self._providers.get(key)
        if provider is None:
            raise ProviderNotRegisteredError(
                f"Provider {key!r} is not registered."
            )
        response = await provider.generate(request)
        if not isinstance(response, ModelResponse):
            raise TypeError("Model providers must return a ModelResponse.")
        return response
