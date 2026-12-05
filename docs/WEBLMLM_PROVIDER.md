# WebLMLM gateway provider

AgbakoAI can call a separately deployed WebLMLM gateway through
`WebLMLMGatewayProvider`. This is a gateway adapter, not an embedded LMLM model
runtime and not proof that LMLM-Core is installed or executing.

## Configuration

Construct the provider in trusted application composition code:

```python
from agbakoai.providers import ProviderRegistry
from agbakoai.providers.weblmlm import WebLMLMGatewayProvider

providers = ProviderRegistry()
providers.register(
    "weblmlm",
    WebLMLMGatewayProvider(
        base_url="http://127.0.0.1:8787",
        api_key=None,
        timeout=60,
    ),
)
```

Use a deployment-configured gateway URL and secret. Never accept either value
from an agent task payload. The adapter accepts an HTTP(S) URL with no embedded
credentials, query string, or fragment. Use HTTPS outside trusted local
network environments.

## Supported contract

- `POST {base_url}/v1/responses`: sends `model`, `input`, and `stream: false`;
  optional `instructions` is read from `ModelRequest.parameters`.
- Sends `Authorization: Bearer ...` only when an API key is configured.
- Normalizes the documented gateway SDK response fields `output` or `text`,
  optional `model`, `usage`, and `id`.
- `GET /v1/models` and `GET /v1/capabilities` are exposed as explicit
  discovery methods. The current WebLMLM repository documents that its model
  list is empty until model artifacts are registered.
- HTTP errors are normalized to `WebLMLMGatewayError`, retaining status and
  provider error code without logging request content or credentials.
- HTTP client cancellation propagates through the async call; configure a
  bounded timeout and close internally owned clients with `await provider.aclose()`.

Streaming is intentionally rejected for now. WebLMLM's gateway forwards the
upstream response body, but its documentation does not define a normalized
stream event schema. AgbakoAI must not invent one. Streaming can be added after
the upstream event format and cancellation semantics are contract-tested.

## Runtime boundary

WebLMLM's gateway accepts `LMLM_PROVIDER_URL` and optional `LMLM_API_KEY` on
its own server. Those variables configure the gateway's upstream provider; they
are not the AgbakoAI adapter settings. AgbakoAI's `WebLMLMGatewayProvider`
connects to the WebLMLM gateway URL. A real LMLM-Core/LMLM-Runtime provider
still needs to be installed behind that gateway and validated with a model
fixture. Do not report successful LMLM inference merely because the gateway
health endpoint responds.
