"""FastAPI transport layer for the AgbakoAI runtime."""
import hmac
import os
from typing import Any

from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from .errors import IndustryNotSupported, TaskNotSupported
from .runtime import TaskRegistry


class TaskRequest(BaseModel):
    data: dict[str, Any] = Field(default_factory=dict)


def create_app(
    registry: TaskRegistry | None = None,
    *,
    api_key: str | None = None,
    environment: str | None = None,
) -> FastAPI:
    runtime = registry or TaskRegistry()
    configured_key = (
        api_key if api_key is not None else os.getenv("AGBAKOAI_API_KEY")
    )
    runtime_environment = (
        environment or os.getenv("AGBAKOAI_ENV", "development")
    ).lower()
    app = FastAPI(title="AgbakoAI", version="0.2.0")
    app.state.task_registry = runtime

    async def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
        if not configured_key:
            if runtime_environment == "production":
                raise HTTPException(
                    status_code=503,
                    detail="API authentication is not configured.",
                )
            return
        if x_api_key is None or not hmac.compare_digest(x_api_key, configured_key):
            raise HTTPException(status_code=401, detail="Invalid API credentials.")

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok", "service": "agbakoai"}

    @app.get(
        "/v1/industries",
        tags=["runtime"],
        dependencies=[Depends(require_api_key)],
    )
    async def industries() -> dict[str, list[str]]:
        return {"industries": list(runtime.industries())}

    @app.post(
        "/v1/tasks/{industry}/{task}",
        tags=["runtime"],
        dependencies=[Depends(require_api_key)],
    )
    async def run_task(
        industry: str,
        task: str,
        request: TaskRequest,
    ) -> dict[str, Any]:
        try:
            result = await runtime.run(industry, task, request.data)
            return {"industry": industry, "task": task, "result": result}
        except (IndustryNotSupported, TaskNotSupported) as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    return app


app = create_app()
