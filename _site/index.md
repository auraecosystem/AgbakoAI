# AgbakoAI

Modular application and agent-workflow framework providing a controlled, model-provider-neutral runtime for registering domain modules, dispatching tasks, and exposing application capabilities through a FastAPI transport layer.

## Architecture & Boundaries

| Path / Layer | Responsibility | Contract & Boundary Invariant |
| :--- | :--- | :--- |
| `agbakoai/` | Canonical runtime and FastAPI application (`agbakoai.app:app`, `create_app`) | Inference engines reside behind adapter interfaces rather than inside the core application contract. |
| `tests/` | Deterministic runtime and API contract tests | Must pass via `python -m pytest -q` prior to release. |
| `docs/RECONSTRUCTION.md` | Architecture boundaries and staged migration plan | Defines transition rules from legacy code to the canonical runtime slice. |
| `SECURITY.md` | Credential handling and security requirements | Never commit secrets or `.env` files; rotate any exposed credential at its issuer. |
| Legacy directories | Retained compatibility code during staged migration | Not claimed integrated or production-ready; kept until consumers and data dependencies are verified. |

### Runtime Contract

- **Module Subclassing:** Domain modules inherit from `AgentModule`.
- **Task Exposure:** Only methods decorated with `@ai_task` are exposed for task dispatch.
- **Explicit Registration:** Register modules explicitly through `TaskRegistry`; never dynamically import Python modules from user input.
- **Default Registry:** The default application starts with an empty registry; composition code must explicitly register modules via `create_app(registry)`.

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
