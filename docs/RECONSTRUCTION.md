# AgbakoAI reconstruction plan

## Product boundary
AgbakoAI is the application and agent-workflow layer: it registers domain modules, dispatches tasks, manages workflow state, and exposes controlled interfaces. It is not itself a foundation model. Model inference belongs behind a provider-neutral adapter; AgbakoAI should not hard-code a model vendor.

## Target architecture
1. Transport: FastAPI routes, request validation, health and readiness.
2. Application runtime: explicit task registry, lifecycle, policy checks, cancellation and tracing.
3. Agent modules: isolated domain capabilities with typed inputs and outputs.
4. Model adapters: provider-neutral interfaces to local or remote inference runtimes.
5. Knowledge and persistence: versioned schemas, migrations, retrieval and access-controlled memory.
6. Execution policy: authentication, authorization, tool allowlists, quotas and audit events.
7. Evaluation: deterministic unit tests, contract tests, model evaluations and reproducible benchmarks.

## Current implementation slice
The agbakoai package introduces an explicit in-process task registry and a FastAPI transport factory. Task invocation supports synchronous and asynchronous handlers; only methods decorated with ai_task are exposed. The registry does not dynamically import modules from user-controlled names.

## Migration rules
- Preserve legacy code until consumers and data dependencies are mapped.
- Do not delete model assets, datasets, workflows, or domain modules solely because they appear unused.
- Do not load secrets from tracked environment files. Rotate any credential that was ever committed.
- Consolidate to one API entry point only after compatibility routes and clients have been mapped.
- Keep model execution behind interfaces and require explicit capability, resource, and safety policies.

## Verification status
This repository change is source-level only. Automated tests and container builds must run in CI or a local environment before release. No production readiness is implied.
