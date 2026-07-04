# TruthExpiry operations runbooks

Deployment, hosting, and secrets rotation.

<a id="mcp-deployment"></a>

## MCP deployment

### Prerequisites

- Two containers or processes: Slack worker + lifecycle MCP
- Private network path from worker to MCP URL
- Secrets injected via environment (never baked into images)
- Set `TRUTH_EXPIRY_LIFECYCLE_MCP_HEALTH_URL` in production when health is not on the default derived port

### Deploy sequence

1. Deploy lifecycle MCP first; wait for `/readyz` on the health port (default `8001`).
2. Configure worker `TRUTH_EXPIRY_LIFECYCLE_MCP_URL` and `TRUTH_EXPIRY_LIFECYCLE_MCP_AUTH_TOKEN`.
3. Deploy worker; confirm `/healthz` then `/readyz` on port `8080`.
4. Run `python app.py --check` in CI or init container before rolling traffic.

The worker **stays alive** when MCP is temporarily unavailable at startup or runtime. `/readyz` remains 503 until MCP recovers; orchestrators should not route traffic until ready. MCP readiness uses one immediate probe plus a continuous background monitor with bounded internal backoff; there is no total startup deadline.

### Smoke tests

```powershell
curl -f http://127.0.0.1:8001/healthz
curl -f http://127.0.0.1:8001/readyz
curl -f http://127.0.0.1:8080/healthz
```

MCP `/readyz` is unauthenticated — restrict to private networking.

### Rollback triggers

- Worker `/readyz` stays `503` for an extended period while MCP is required (investigate MCP or networking)
- MCP dataset fails to load at startup
- Elevated `requests_total{outcome=failure}` without upstream incident

### Rollback

1. Scale worker to zero or revert to previous image tag.
2. MCP can remain running if dataset contract unchanged.
3. Verify fake-mode worker starts in staging before re-attempting live rollout.

### Shutdown

Worker shutdown closes Socket Mode intake before draining in-flight requests. Expect `/readyz` 503 immediately when draining begins.

---

<a id="render-github"></a>

## Render (GitHub lifecycle worker)

Single **Web Service** running the Slack Socket Mode worker. Lifecycle evidence comes from GitHub Issues labels in your repo; no lifecycle MCP process is required.

### Before you deploy

1. **Stop local `python app.py`** — Slack allows only one active Socket Mode connection per `SLACK_APP_TOKEN`. Running locally and on Render at the same time causes missed events.
2. Confirm GitHub issues are seeded (`scripts/seed_github_lifecycle_issues.py`) and demo channel messages exist if judges will test RTS.
3. Have these secrets ready (same values as your working `.env`):
   - `SLACK_BOT_TOKEN`
   - `SLACK_APP_TOKEN`
   - `OPENAI_API_KEY`
   - `TRUTH_EXPIRY_GITHUB_TOKEN` (read access to lifecycle issues)

### Option A — Blueprint (recommended)

1. Push `render.yaml` to GitHub.
2. In [Render](https://dashboard.render.com/) → **New** → **Blueprint** → connect this repository.
3. When prompted, set the four secret env vars above (Render marks them `sync: false` in the blueprint).
4. Deploy. First build uses `Dockerfile` (~3–5 minutes).

### Option B — Manual web service

1. **New** → **Web Service** → connect repo.
2. **Environment**: Docker.
3. **Dockerfile path**: `./Dockerfile`.
4. **Health check path**: `/healthz`.
5. Set env vars:

| Variable | Value |
|----------|--------|
| `TRUTH_EXPIRY_HEALTH_HOST` | `0.0.0.0` |
| `TRUTH_EXPIRY_HEALTH_PORT` | Render injects `PORT` — set this to **`${PORT}`** in the dashboard (or use blueprint `fromService` binding). |
| `TRUTH_EXPIRY_LIFECYCLE_SOURCE` | `github` |
| `TRUTH_EXPIRY_GITHUB_LIFECYCLE_REPO` | `owner/repo` (e.g. `prabhakaran-jm/truthexpiry`) |
| `TRUTH_EXPIRY_CLAIM_EXTRACTOR` | `live` |
| `TRUTH_EXPIRY_LOG_FORMAT` | `json` (optional) |
| `SLACK_BOT_TOKEN` | secret |
| `SLACK_APP_TOKEN` | secret |
| `OPENAI_API_KEY` | secret |
| `TRUTH_EXPIRY_GITHUB_TOKEN` | secret |

Do **not** set `TRUTH_EXPIRY_USE_FAKES`, `TRUTH_EXPIRY_LIFECYCLE_MCP_URL`, or MCP auth vars.

### Verify

From your machine (replace with the service URL from Render):

```powershell
curl -f https://YOUR-SERVICE.onrender.com/healthz
curl -f https://YOUR-SERVICE.onrender.com/readyz
```

`/readyz` should show `"lifecycle_mcp": "skipped"` and `"socket_mode": "ok"` after Socket Mode connects (may take ~30s on cold start).

In Slack, @mention the bot in `#truthexpiry_demo` with:

`Is report export available on the Starter plan?`

Expect a labeled reply (e.g. SUPERSEDED · PROD-482).

### Operations

| Topic | Notes |
|-------|--------|
| **Uptime** | Free tier may sleep after idle; Render health checks on `/healthz` usually keep the service warm. Upgrade to a paid instance for hackathon judging if you see cold-start delays. |
| **Logs** | Render → service → **Logs**. Message text is never logged. |
| **Flip demo** | Edit GitHub issue labels (e.g. #10 `te:value:disabled` → `enabled`); no redeploy needed. |
| **Rollback** | Suspend or delete the Render service; restart local worker only after Render is stopped. |

### What this does not deploy

- Lifecycle MCP server (`Dockerfile.lifecycle-mcp`, `docker-compose.yml` MCP service)
- Metrics sidecar (`TRUTH_EXPIRY_METRICS_ENABLED` stays off)
- Redis or any persistence layer

For MCP-based lifecycle, see [MCP deployment](#mcp-deployment) and run worker + MCP as two services on a private network.

---

<a id="secrets-rotation"></a>

## Secrets rotation

### Slack tokens

1. Rotate `SLACK_APP_TOKEN` and `SLACK_BOT_TOKEN` in the Slack app settings.
2. Update platform secret store entries.
3. Rolling restart worker pods/processes one at a time.
4. Confirm `/readyz` returns 200 and Socket Mode reconnects.

### MCP bearer token

1. Generate new `TRUTH_EXPIRY_LIFECYCLE_MCP_AUTH_TOKEN`.
2. Update MCP server environment and restart MCP.
3. Update worker environment with the same token; restart worker.
4. Verify worker `/readyz` returns 200 (background MCP monitor will pick up recovery).

### OpenAI API key

1. Rotate key in OpenAI dashboard.
2. Update `OPENAI_API_KEY` in worker secret store.
3. Restart worker only (MCP unaffected).
4. Run a live extraction smoke query in staging.

### Verification

- Error messages name variables only; never log rotated values.
- `python app.py --check` must not require any secret values.
