import pytest

from agbakoai.providers import ModelRequest, ModelResponse, ProviderRegistry
from agbakoai.providers.registry import ProviderNotRegisteredError


class FakeProvider:
    async def generate(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(
            model_id=request.model_id,
            output={"echo": request.input},
            metadata={"provider": "fake"},
        )


@pytest.mark.asyncio
async def test_provider_registry_dispatches_to_injected_provider():
    registry = ProviderRegistry()
    registry.register("local-test", FakeProvider())
    request = ModelRequest(model_id="demo-model", input={"prompt": "hello"})
    response = await registry.generate("local-test", request)
    assert response.model_id == "demo-model"
    assert response.output == {"echo": {"prompt": "hello"}}


@pytest.mark.asyncio
async def test_unknown_provider_fails_closed():
    with pytest.raises(ProviderNotRegisteredError):
        await ProviderRegistry().generate(
            "unknown", ModelRequest(model_id="demo", input="hello")
        )


def test_duplicate_provider_registration_is_rejected():
    registry = ProviderRegistry()
    registry.register("local-test", FakeProvider())
    with pytest.raises(ValueError):
        registry.register("local-test", FakeProvider())
