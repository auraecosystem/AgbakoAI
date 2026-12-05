import httpx
import pytest
from agbakoai.app import create_app
from agbakoai.runtime import AgentModule, TaskRegistry, ai_task

class EchoModule(AgentModule):
    @ai_task
    async def echo(self, payload):
        return payload

@pytest.mark.asyncio
async def test_health_and_task_routes():
    registry = TaskRegistry()
    registry.register("demo", EchoModule())
    app = create_app(registry)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        health = await client.get("/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        response = await client.post("/v1/tasks/demo/echo", json={"data": {"x": 1}})
        assert response.status_code == 200
        assert response.json()["result"] == {"x": 1}
