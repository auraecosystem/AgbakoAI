"""HTTP adapter for the documented WebLMLM gateway contract."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

import httpx

from .contracts import ModelRequest, ModelResponse


class WebLMLMGatewayError(RuntimeError):
    """A normalized error returned by the WebLMLM gateway."""

    def __init__(
        self, message: str, *, status_code: int | None = None, code: str | None = None
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.code = code


class WebLMLMGatewayProvider:
    """Calls a configured WebLMLM gateway; it does not load LMLM itself.

    The base URL is trusted deployment configuration, never request input.
    Streaming is deliberately not exposed until a stable event schema exists.
    """

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        timeout: float = 60.0,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        parsed = urlsplit(base_url)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or parsed.username
            or parsed.password
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("base_url must be a trusted HTTP(S) origin or path.")
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self._owns_client = client is None
        self._client = client or httpx.AsyncClient(timeout=timeout)

    async def generate(self, request: ModelRequest) -> ModelResponse:
        if request.parameters.get("stream", False):
            raise NotImplementedError(
                "Streaming is unavailable until the gateway event schema is defined."
            )
        unsupported = set(request.parameters) - {"instructions", "stream"}
        if unsupported:
            names = ", ".join(sorted(unsupported))
            raise ValueError(f"Unsupported WebLMLM request parameters: {names}")

        payload: dict[str, Any] = {
            "model": request.model_id,
            "input": request.input,
            "stream": False,
        }
        instructions = request.parameters.get("instructions")
        if instructions is not None:
            if not isinstance(instructions, str):
                raise TypeError("instructions must be a string.")
            payload["instructions"] = instructions

        response = await self._client.post(
            f"{self.base_url}/v1/responses",
            json=payload,
            headers=self._headers(),
        )
        body = self._decode_body(response)
        if response.is_error:
            error = body.get("error", {}) if isinstance(body, dict) else {}
            raise WebLMLMGatewayError(
                str(error.get("message") or "WebLMLM gateway request failed."),
                status_code=response.status_code,
                code=error.get("code"),
            )
        if not isinstance(body, dict):
            raise WebLMLMGatewayError("Gateway response must be a JSON object.")

        if "output" in body:
            output = body["output"]
        elif "text" in body:
            output = body["text"]
        else:
            raise WebLMLMGatewayError(
                "Gateway response contains neither 'output' nor 'text'."
            )

        raw_usage = body.get("usage", {})
        usage = (
            {
                key: value
                for key, value in raw_usage.items()
                if isinstance(value, (int, float)) and not isinstance(value, bool)
            }
            if isinstance(raw_usage, dict)
            else {}
        )
        metadata = {key: body[key] for key in ("id",) if key in body}
        return ModelResponse(
            model_id=str(body.get("model") or request.model_id),
            output=output,
            usage=usage,
            metadata=metadata,
        )

    async def list_models(self) -> list[dict[str, Any]]:
        response = await self._client.get(
            f"{self.base_url}/v1/models", headers=self._headers()
        )
        body = self._decode_body(response)
        if response.is_error:
            self._raise_gateway_error(response, body)
        models = body.get("models") if isinstance(body, dict) else None
        if not isinstance(models, list):
            raise WebLMLMGatewayError("Gateway model list has an invalid schema.")
        return [item for item in models if isinstance(item, dict)]

    async def capabilities(self) -> dict[str, Any]:
        response = await self._client.get(
            f"{self.base_url}/v1/capabilities", headers=self._headers()
        )
        body = self._decode_body(response)
        if response.is_error:
            self._raise_gateway_error(response, body)
        if not isinstance(body, dict):
            raise WebLMLMGatewayError("Gateway capabilities have an invalid schema.")
        return body

    async def aclose(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    def _headers(self) -> dict[str, str]:
        if self.api_key:
            return {"authorization": f"Bearer {self.api_key}"}
        return {}

    @staticmethod
    def _decode_body(response: httpx.Response) -> Any:
        try:
            return response.json()
        except ValueError:
            return {}

    @staticmethod
    def _raise_gateway_error(response: httpx.Response, body: Any) -> None:
        error = body.get("error", {}) if isinstance(body, dict) else {}
        raise WebLMLMGatewayError(
            str(error.get("message") or "WebLMLM gateway request failed."),
            status_code=response.status_code,
            code=error.get("code"),
        )
