# AgbakoAI

AgbakoAI is a modular application and agent-workflow framework. It provides a controlled runtime for registering domain modules, dispatching tasks, and exposing application capabilities through an API. It is designed to remain model-provider neutral: inference engines are adapters behind the application boundary, not the identity of the platform.

## Architecture

- `agbakoai/` — canonical runtime and FastAPI transport.
- `tests/` — deterministic runtime and API contract tests.
- `docs/RECONSTRUCTION.md` — architecture boundary and staged migration plan.
- `SECURITY.md` — credential handling and application security requirements.
- Legacy directories are retained during migration until their consumers and data dependencies are verified.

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

The API currently exposes:

- `GET /health`
- `GET /v1/industries`
- `POST /v1/tasks/{industry}/{task}` with JSON body `{"data": {}}`

The default app starts with an empty registry. Production modules must be registered by application composition code. Authentication, authorization, quotas, and audit logging are mandatory before exposing task execution to untrusted clients.

## Container

```bash
docker build -t agbakoai:local .
docker run --rm -p 8000:8000 agbakoai:local
```

## Security

Do not commit environment files or credentials. Any credential ever committed to repository history must be treated as exposed and rotated at its issuer. See [SECURITY.md](SECURITY.md).

## Status

The reconstruction branch introduces a new canonical runtime and API slice while retaining legacy code for controlled migration. It is not a claim that all legacy subsystems are integrated or production-ready. CI must pass before release.
