# TruthExpiry documentation

| Topic | Document |
| --- | --- |
| Operations (deploy, Render, secrets) | [`runbooks/README.md`](runbooks/README.md) |
| Architecture diagram source | [`architecture/truthexpiry-architecture.mmd`](architecture/truthexpiry-architecture.mmd) |
| Diagram export commands | [`assets/README.md`](assets/README.md) |
| Socket Mode readiness notes | [`internal/socket_mode_connection_state.md`](internal/socket_mode_connection_state.md) |
| Agent and contributor rules | [`../AGENTS.md`](../AGENTS.md) |
| Pre-merge checklist | [`../REVIEW.md`](../REVIEW.md) |

**Preflight:** `python scripts/demo_preflight.py --profile backup-b` (offline) or `--profile live` when services are up. See [`.env.sample`](../.env.sample) for configuration.
