import httpx
import pytest

from agbakoai.providers import ModelRequest
from agbakoai.providers.weblmlm import (
    WebLMLMGatewayError,
    WebLMLMGatewayProvider,
)


@pytest.mark.asyncio
async def test_generate_maps_request_and_normalizes_response():
    observed = {}

    def handler(request):
        observed["url"] = str(request.url)
        observed["authorization"] = request.headers.get("authorization")
        observed["payload"] = request.read().decode()
        return httpx.Response(
            200,
            json={
                "id": "resp-1",
                "model": "lmlm-small",
                "output": "Hello from the gateway",
                "usage": {"input_tokens": 4, "output_tokens": 5},
            },
        )

    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    provider = WebLMLMGatewayProvider(
        "http://localhost:8787", api_key="gateway-secret", client=client
    )
    result = await provider.generate(
        ModelRequest(
            model_id="lmlm-small",
            input="Hello",
            parameters={"instructions": "Be concise"},
        )
    )
    assert observed["url"] == "http://localhost:8787/v1/responses"
    assert observed["authorization"] == "Bearer gateway-secret"
    assert '"instructions":"Be concise"' in observed["payload"]
    assert result.output == "Hello from the gateway"
    assert result.model_id == "lmlm-small"
    assert result.usage == {"input_tokens": 4, "output_tokens": 5}
    assert result.metadata == {"id": "resp-1"}
    await client.aclose()


@pytest.mark.asyncio
async def test_text_response_field_is_supported():
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(200, json={"text": "plain text"})
        )
    )
    provider = WebLMLMGatewayProvider("http://localhost:8787", client=client)
    result = await provider.generate(ModelRequest(model_id="demo", input="Hi"))
    assert result.output == "plain text"
    await client.aclose()


@pytest.mark.asyncio
async def test_gateway_errors_are_normalized():
    client = httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(
                503,
                json={
                    "error": {
                        "code": "provider_not_configured",
                        "message": "No provider configured",
                    }
                },
            )
        )
    )
    provider = WebLMLMGatewayProvider("http://localhost:8787", client=client)
    with pytest.raises(WebLMLMGatewayError) as caught:
        await provider.generate(ModelRequest(model_id="demo", input="Hi"))
    assert caught.value.status_code == 503
    assert caught.value.code == "provider_not_configured"
    await client.aclose()


def test_invalid_gateway_urls_are_rejected():
    with pytest.raises(ValueError):
        WebLMLMGatewayProvider("file:///tmp/provider")
    with pytest.raises(ValueError):
        WebLMLMGatewayProvider("https://user:password@example.com")


@pytest.mark.asyncio
async def test_streaming_is_rejected_until_event_schema_is_stable():
    provider = WebLMLMGatewayProvider("http://localhost:8787")
    with pytest.raises(NotImplementedError):
        await provider.generate(
            ModelRequest(
                model_id="demo", input="Hi", parameters={"stream": True}
            )
        )
    await provider.aclose()
