# AgbakoAI

AgbakoAI is a modular application and agent-workflow framework. It provides a controlled runtime for registering domain modules, dispatching tasks, and exposing application capabilities through an API. It is model-provider neutral: inference engines belong behind adapter interfaces, not at the centre of the application contract.

## Architecture

- `agbakoai/` — canonical runtime and FastAPI transport.
- `tests/` — deterministic runtime and API contract tests.
- `docs/RECONSTRUCTION.md` — architecture boundary and staged migration plan.
- `SECURITY.md` — credential handling and application security requirements.
- Legacy directories are retained during migration until consumers and data dependencies are verified.

### Runtime contract

Agent modules extend `AgentModule`. Only methods decorated with `@ai_task` are exposed. Register modules explicitly with `TaskRegistry`; user input is never used to dynamically import Python modules.

```python
from agbakoai.app import create_app
from agbakoai.runtime import AgentModule, TaskRegistry, ai_task

class DemoModule(AgentModule):
    @ai_task
    async def echo(self, payload):
        return payload

registry = TaskRegistry()
registry.register("demo", DemoModule())
app = create_app(registry)
```

## Development

Python 3.10 or newer is required.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[test]"
python -m pytest -q
uvicorn agbakoai.app:app --reload
```

The API exposes `GET /health`, `GET /v1/industries`, and `POST /v1/tasks/{industry}/{task}` with JSON body `{"data": {}}`. The default application starts with an empty registry. Application composition code must register modules explicitly.

Runtime routes accept an `X-API-Key` header when `AGBAKOAI_API_KEY` is configured. In production mode (`AGBAKOAI_ENV=production`), missing API-key configuration fails closed with HTTP 503. This API-key mechanism is a minimal boundary, not a substitute for production identity, role-based authorization, rate limiting, secret rotation, or audit controls.

## Container

```bash
docker build -t agbakoai:local .
docker run --rm -p 8000:8000 -e AGBAKOAI_ENV=production -e AGBAKOAI_API_KEY="$AGBAKOAI_API_KEY" agbakoai:local
```

## Security

Do not commit environment files or credentials. Any credential ever committed to repository history must be treated as exposed and rotated at its issuer. See [SECURITY.md](SECURITY.md).

## Status

The reconstruction branch introduces a canonical runtime and API slice while retaining legacy code for controlled migration. It does not claim that legacy subsystems are integrated or production-ready. CI must pass before release.
