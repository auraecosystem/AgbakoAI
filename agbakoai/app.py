"""FastAPI transport layer for the AgbakoAI runtime."""
from typing import Any
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .errors import IndustryNotSupported, TaskNotSupported
from .runtime import TaskRegistry

class TaskRequest(BaseModel):
    data: dict[str, Any] = Field(default_factory=dict)

def create_app(registry: TaskRegistry | None = None) -> FastAPI:
    runtime = registry or TaskRegistry()
    app = FastAPI(title="AgbakoAI", version="0.2.0")
    app.state.task_registry = runtime
    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "agbakoai"}
    @app.get("/v1/industries", tags=["runtime"])
    async def industries() -> dict[str, list[str]]:
        return {"industries": list(runtime.industries())}
    @app.post("/v1/tasks/{industry}/{task}", tags=["runtime"])
    async def run_task(industry: str, task: str, request: TaskRequest) -> dict[str, Any]:
        try:
            result = await runtime.run(industry, task, request.data)
            return {"industry": industry, "task": task, "result": result}
        except (IndustryNotSupported, TaskNotSupported) as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
    return app

app = create_app()
