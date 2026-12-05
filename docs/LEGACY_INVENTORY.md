# Legacy architecture inventory

This document records source-level observations from the original `main` branch. It is a migration map, not a claim that every legacy subsystem has been executed. Legacy code is retained until its consumers, data, and operational requirements are mapped.

## Canonical direction

- `agbakoai/runtime.py`: explicit, in-process task registry. It exposes only decorated methods and supports synchronous and asynchronous handlers.
- `agbakoai/app.py`: canonical FastAPI transport. Runtime routes are protected by the configured API key; production fails closed when the key is absent.
- `agbakoai/providers/`: provider-neutral model request/response contract, explicit provider registry, and an optional HTTPX-backed WebLMLM gateway adapter. It does not bundle a model vendor SDK, model weights, or inference engine.
- `LMLM` or another model runtime should be integrated through a provider implementation injected by application composition. The agent/application layer must not own model weights or inference engine lifecycle.

## Legacy components and migration disposition

| Area | Observed source | Current finding | Disposition |
|---|---|---|---|
| Legacy Python agent | `Agbako_ai.py` | Separate decorator/base-module implementation; demo tasks return simulated strings; module discovery relies on a `modules` directory and naming convention. | Preserve; adapt only after its task contracts are mapped. |
| Domain modules | `module/healthcare.py`, `module/finance.py`, `module/education.py` | Methods return placeholder strings; no verified domain inference. | Treat as examples, not production capabilities. |
| Dynamic domain loader | `module/__init__.py` | Imports `modules.*` while the observed directory is `module/`; some configured names are misspelled. It dispatches with unrestricted `getattr`. | Do not connect to canonical runtime; replace with explicit registrations and allowlisted task declarations. |
| ML examples | `module/disease_prediction.py`, `module/crop_predicition.py` | Training executes at import time on tiny illustrative datasets; split sizes and metrics are not meaningful evidence of model quality. | Move training into explicit commands; require dataset contracts and evaluation protocol. |
| Training scripts | `scripts/ai_setup.py`, `scripts/evaluate_model.py`, `scripts/predict.py` | Source contains indentation problems, missing module references, or placeholder inputs; importing may execute configuration or print/log at module load. | Keep out of application import path; repair individually with tests. |
| Model configuration | `model_config.py` | Imports Torch, CPU-feature detection, and Petals at module import; contains fixed model IDs, public peer configuration, and a CPU device setting. | Convert to validated configuration and lazy provider implementations; no import-time model loading. |
| FastAPI variants | `main.py`, `backend/main.py`, `backend/auth.py` | Multiple app instances and routes; hard-coded demo treatment logic; fake token verification; dynamic imports; async detection is incorrect in one path. | Migrate clients to canonical API after endpoint compatibility mapping. |
| JWT middleware | `auth_middleware.py` | Self-imports its own middleware class before declaration and embeds a placeholder signing secret. | Do not mount; replace with separately tested authentication dependency and secret configuration. |
| Express authentication | `backend/server.js`, `backend/controllers/userController.js` | Separate Express login route; depends on database model and JWT secret; no verified shared session contract with Python API. | Defer until identity architecture and storage are chosen. |
| Flask upload app | `app/app.py` | Saves uploads using client filename, extension-only checks, and debug mode. | Isolate; do not expose until path, content, size, and access validation are added. |
| Frontend | `frontend/src/api.js`, `backend/api.js`, `app/app.js` | Multiple API clients use different base URLs and route shapes; frontend package manifest is incomplete. | Choose one frontend/API contract before wiring UI to the new runtime. |
| Persistence | `backend/database.py`, `core/*knowledge.py`, `database/*` | Multiple SQLite/SQLAlchemy-oriented approaches; no single verified migration/schema lifecycle. | Inventory data ownership and schemas before selecting a persistence adapter. |
| Domain services | `api/*_service.py`, `core/treatment_predictor.py` | Multiple Flask services and predictor code; imports and naming differ from observed model files; no shared API lifecycle. | Treat as prototypes; migrate one bounded capability at a time with tests. |
| Go/C/C++ artifacts | root `main.go`, `go.mod`, `src/`, `Aexample.com/` | Mixed language trees and nonstandard Go metadata/artifacts appear alongside Python application files. | Separate into independently buildable components only after ownership and intended role are confirmed. |
| Node package metadata | root `package.json` | Metadata identifies WalletConnect Core rather than AgbakoAI. | Do not use as AgbakoAI frontend manifest; establish provenance before reuse or removal. |

## Integration rules

1. The canonical runtime owns task registration and dispatch; legacy apps must not create parallel registries.
2. Model inference is accessed only through `ModelProvider` implementations registered explicitly in `ProviderRegistry`.
3. Provider IDs and task IDs are configuration-controlled; user input must never become an import path or arbitrary method lookup.
4. No domain module is enabled until it has typed input/output contracts, authorization policy, tests, and evidence that its outputs are fit for the declared use.
5. Healthcare-related prototypes are not clinical decision support. They require qualified clinical review, validated data, and regulatory assessment before any real-world use.
6. Keep model loading lazy and outside web-worker startup; expose health/readiness separately from model capability status.
7. Do not delete datasets, model artifacts, frontend assets, or legacy services until consumers and retention requirements are verified.

## Provider integration boundary

`WebLMLMGatewayProvider` calls the documented WebLMLM gateway `POST /v1/responses` contract and exposes model/capability discovery. This is an HTTP gateway adapter, not direct LMLM-Core execution. The WebLMLM repository documents that its gateway forwards to a separately configured upstream provider and currently returns an empty model list until artifacts are registered. Streaming remains disabled until a stable event schema and cancellation contract are verified. Direct LMLM runtime integration, tool execution, memory, and domain workflows remain separate work.
