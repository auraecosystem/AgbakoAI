import httpx
import pytest

from agbakoai.app import create_app
from agbakoai.runtime import AgentModule, TaskRegistry, ai_task


class EchoModule(AgentModule):
    @ai_task
    async def echo(self, payload):
        return payload


async def make_client(app):
    transport = httpx.ASGITransport(app=app)
    return httpx.AsyncClient(transport=transport, base_url="http://test")


@pytest.mark.asyncio
async def test_health_and_task_routes():
    registry = TaskRegistry()
    registry.register("demo", EchoModule())
    async with await make_client(create_app(registry)) as client:
        health = await client.get("/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        response = await client.post(
            "/v1/tasks/demo/echo", json={"data": {"x": 1}}
        )
        assert response.status_code == 200
        assert response.json()["result"] == {"x": 1}


@pytest.mark.asyncio
async def test_production_requires_configured_authentication():
    async with await make_client(create_app(environment="production")) as client:
        response = await client.get("/v1/industries")
        assert response.status_code == 503


@pytest.mark.asyncio
async def test_configured_api_key_is_enforced():
    async with await make_client(create_app(api_key="test-secret")) as client:
        denied = await client.get("/v1/industries")
        accepted = await client.get(
            "/v1/industries", headers={"X-API-Key": "test-secret"}
        )
        assert denied.status_code == 401
        assert accepted.status_code == 200
