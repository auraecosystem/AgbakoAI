import pytest

from agbakoai.errors import IndustryNotSupported, TaskNotSupported
from agbakoai.runtime import AgentModule, TaskRegistry, ai_task


class ExampleModule(AgentModule):
    @ai_task
    def sync_echo(self, payload):
        return payload

    @ai_task
    async def async_echo(self, payload):
        return payload

    def private_method(self, payload):
        return "not exposed"


@pytest.mark.asyncio
async def test_sync_and_async_tasks_are_supported():
    registry = TaskRegistry()
    registry.register("example", ExampleModule())
    payload = {"message": "hello"}
    assert await registry.run("example", "sync_echo", payload) == payload
    assert await registry.run("example", "async_echo", payload) == payload


@pytest.mark.asyncio
async def test_unmarked_methods_are_not_exposed():
    registry = TaskRegistry()
    registry.register("example", ExampleModule())
    with pytest.raises(TaskNotSupported):
        await registry.run("example", "private_method", {})


@pytest.mark.asyncio
async def test_unknown_industry_fails_closed():
    with pytest.raises(IndustryNotSupported):
        await TaskRegistry().run("unknown", "run", {})


def test_duplicate_industry_registration_is_rejected():
    registry = TaskRegistry()
    registry.register("example", ExampleModule())
    with pytest.raises(ValueError):
        registry.register("example", ExampleModule())
