# TruthExpiry timed demo recording script

Executable script for the **primary `live` profile** hackathon video.

**Assumed hard maximum: 3:00.** Confirm against the hackathon platform before recording. **Target timeline: 2:45** — leaves ~15 seconds of margin for Slack rendering, cursor movement, transitions, narration pauses, and platform rounding. Do not plan to end at 3:00.

**Operator guide:** [README.md](README.md) · **Capture checklist:** [shot-list.md](shot-list.md)

---

## Timeline overview

| Segment | Time | Duration |
| --- | --- | --- |
| Hook | 0:00–0:15 | 0:15 |
| Architecture promise | 0:15–0:32 | 0:17 |
| Scene 1 — SUPERSEDED | 0:32–1:05 | 0:33 |
| Scene 2 — CURRENT | 1:05–1:28 | 0:23 |
| Scene 3 — safe guidance | 1:28–1:45 | 0:17 |
| Scene 4 — numeric SUPERSEDED | 1:45–2:08 | 0:23 |
| Scene 5 — record flip | 2:08–2:28 | 0:20 |
| Close | 2:28–2:45 | 0:17 |
| **Total (target)** | | **2:45** |

**Dropped from primary video:** MCP outage recovery (Option B). Capture that as an optional supplementary clip per [shot-list.md](shot-list.md) — do not risk the 2:50 budget on live process restarts.

---

## 0:00–0:15 — Hook

| Field | Detail |
| --- | --- |
| **Screen** | Title card, cropped Slack window, or README/architecture opening — **no secret-bearing terminal** |
| **Action** | Hold static or slow pan; no typing yet |
| **Narration** | “The most similar Slack message may be the statement that is already obsolete. **Similarity is not validity.**” |
| **Cursor** | Off-screen or lower corner |
| **Zoom** | N/A |
| **Max wait** | 15 s (narration must finish within segment) |
| **Retake if** | Token, `.env`, or unrelated workspace content visible |
| **Fallback** | Shorten to one sentence if over time; do not skip the tagline |

---

## 0:15–0:32 — Architecture promise

| Field | Detail |
| --- | --- |
| **Screen** | Simplified Mermaid from [README](../../README.md) or full [architecture source](../architecture/truthexpiry-architecture.mmd) — highlight **Probabilistic extraction** vs **Deterministic validation** |
| **Action** | Point to OpenAI box vs labeler/MCP boxes (mouse highlight only) |
| **Narration** | “TruthExpiry searches **public Slack evidence**. OpenAI extracts **zero or one** structured claim. Lifecycle evidence comes from **MCP or GitHub Issues** — same pipeline, same labeler. **Deterministic code** assigns CURRENT, SUPERSEDED, CONFLICTING, or UNVERIFIED. The **model never assigns validity**.” |
| **Cursor** | Trace flow left-to-right |
| **Zoom** | 100–125% on diagram |
| **Max wait** | 17 s |
| **Retake if** | Diagram implies the LLM chooses validity labels |
| **Fallback** | Use README architecture block if export not yet captured |

---

<a id="scene-1-supereded"></a>

## 0:32–1:05 — Scene 1: SUPERSEDED

| Field | Detail |
| --- | --- |
| **Screen** | Public demo channel; TruthExpiry thread with **Block Kit** verdict |
| **Exact query** | `Is report export available on the Starter plan?` |
| **Expected result** | Header **Superseded**; stated value `enabled`; lifecycle timeline **Enabled Jan 01, 2024 (PROD-481)** → **Disabled May 12, 2026 (PROD-482)** |
| **Narration (before send)** | “Here the user asks if report export is **available**. Slack may surface an older **enabled** message—but lifecycle says **disabled** is current.” |
| **Narration (after result)** | “The label is **SUPERSEDED** because **PROD-482** supersedes the older enabled record—not because the model ‘feels’ the answer is wrong.” |
| **Cursor** | Keep status header, **PROD-482**, and Slack evidence links in frame |
| **Zoom** | Slack **125–150%** |
| **Max wait** | **20 s** after send for live RTS + OpenAI + MCP |
| **Retake if** | Wrong label; PROD-482 missing; private content; pasted output |
| **Fallback** | If still pending at 20 s, say “waiting on live services” once, then **stop and retake** |

---

<a id="scene-2-current"></a>

## 1:05–1:28 — Scene 2: CURRENT

| Field | Detail |
| --- | --- |
| **Screen** | Same channel; **new** message or thread (fresh `action_token`) |
| **Exact query** | `Is report export disabled on the Starter plan?` |
| **Expected result** | Header **Current**; lifecycle timeline ending on **Disabled May 12, 2026 (PROD-482)** |
| **Narration** | “Same topic, opposite stated value. **Disabled** matches the current lifecycle record—so the label is **CURRENT** on the same **PROD-482** evidence.” |
| **Cursor** | **Current** header + **PROD-482** visible |
| **Zoom** | 125–150% |
| **Max wait** | **18 s** |
| **Retake if** | SUPERSEDED or wrong PROD ID; truncated response |
| **Fallback** | Retake with new mention/DM if action token stale |

---

<a id="scene-3-no-claim"></a>

## 1:28–1:45 — Scene 3: safe guidance (no claim invented)

| Field | Detail |
| --- | --- |
| **Screen** | Slack thread |
| **Exact query** | `Tell me about report export on the Starter plan.` |
| **Expected result** | Guidance block listing **supported claim families** and example questions — **no** validity header |
| **Narration** | “This is informational—no explicit proposition. TruthExpiry shows what it **can** validate and refuses to invent a label.” |
| **Cursor** | Supported-topics list + absence of Superseded/Current header |
| **Zoom** | 125–150% |
| **Max wait** | **15 s** |
| **Retake if** | A validity label appears on a structured claim |
| **Fallback** | Describe behavior; do not read the full guidance list aloud |

---

## 1:45–2:08 — Scene 4: numeric lifecycle proof

| Field | Detail |
| --- | --- |
| **Screen** | Slack thread |
| **Exact query** | `Is the API rate limit 100 requests for Starter?` |
| **Expected result** | **Superseded**; lifecycle timeline **PROD-511** |
| **Narration** | “The query states an explicit numeric value—**100**. Lifecycle shows **50** is current, so the claim is **SUPERSEDED** on **PROD-511**.” |
| **Cursor** | Superseded header, **PROD-511**, stated value visible |
| **Zoom** | 125–150% |
| **Max wait** | **18 s** |
| **Retake if** | CURRENT or wrong record |
| **Fallback** | Confirm rate-limit seed messages exist ([demo README](README.md)) |

**Prerequisite:** Run `scripts/seed_demo_workspace.py` before recording.

---

<a id="scene-5-record-flip"></a>

## 2:08–2:28 — Scene 5: live record flip (hero beat)

**Primary path — GitHub Issues (recommended):** shows lifecycle authority in a **real external system**. No MCP restart, no hot-reload flag — the adapter has no cache.

**Prerequisite:** worker configured for GitHub lifecycle evidence (see [demo README — GitHub lifecycle evidence](README.md#github-lifecycle-evidence)):

```bash
TRUTH_EXPIRY_LIFECYCLE_SOURCE=github
TRUTH_EXPIRY_GITHUB_LIFECYCLE_REPO=owner/repo
TRUTH_EXPIRY_GITHUB_TOKEN=github_pat_...
python scripts/seed_github_lifecycle_issues.py --demo-core
```

| Field | Detail |
| --- | --- |
| **Screen** | GitHub issue for **PROD-482** (crop token) + Slack thread |
| **Step 0** (~5 s) | Show issue labels: `te:record:PROD-482`, `te:value:disabled`, `te:state:SHIPPED`, etc. |
| **Step 1** | Run Scene 1 query: `Is report export available on the Starter plan?` → **SUPERSEDED** with timeline `Enabled … PROD-481` → `Disabled … PROD-482` |
| **Step 2** | On GitHub, change `te:value:disabled` → `te:value:enabled` (or edit the Value line in the issue body) |
| **Step 3** | Re-run the **same query** in a fresh thread → **CURRENT** on the same evidence |
| **Narration** | “Slack still says **enabled**. We changed the **authoritative GitHub issue** — not the model. Same question, same evidence — the verdict flips from **SUPERSEDED** to **CURRENT**.” |
| **Cursor** | Pause on lifecycle timeline block for at least 3 seconds on the second result |
| **Zoom** | **150%** on lifecycle timeline block; GitHub labels readable in Step 0 |
| **Max wait** | **20 s** per query |
| **Retake if** | Verdict does not flip after label edit; timeline unreadable |
| **Fallback** | MCP JSON hot-reload path below |

### Fallback — MCP dataset hot reload

If GitHub mode is unavailable, use MCP with dataset hot reload (see [demo README — Live record flip](README.md#live-record-flip-for-scene-5)):

```bash
TRUTH_EXPIRY_LIFECYCLE_MCP_DATASET_PATH=lifecycle_mcp/data/lifecycle_records.json
TRUTH_EXPIRY_LIFECYCLE_MCP_DATASET_HOT_RELOAD=1
```

| Field | Detail |
| --- | --- |
| **Screen** | Slack thread + editor with `lifecycle_records.json` (crop secrets) |
| **Step 1** | Scene 1 query → **SUPERSEDED** |
| **Step 2** | Edit **PROD-482** `value` from `disabled` to `enabled`; save file (no MCP restart) |
| **Step 3** | Re-run the same query → **CURRENT** |
| **Narration** | “We updated the authoritative lifecycle record. Same question — the verdict flips.” |
| **Fallback** | Stop MCP → edit record → restart MCP (~15 s); worker recovers without restart |

This scene replaces the former **operational proof** segment in the primary cut. Judges care about the validity flip, not curl output.

---

## 2:28–2:45 — Close

| Field | Detail |
| --- | --- |
| **Screen** | Slack SUPERSEDED crop, GitHub issue labels, or architecture thumbnail — no secrets |
| **Narration** | “TruthExpiry separates **what Slack retrieved** from **what lifecycle authority says today**. Same pipeline for MCP or GitHub Issues. **The model extracts. Deterministic systems decide what is still valid.**” |
| **Max wait** | 17 s |
| **Retake if** | Closing claims universal truth or undeployed production URL |
| **Do not claim** | Final video URL, `v1.0.0` tag, or signed live acceptance |

---

## Supplementary clips (not in primary 2:50 video)

### Operational health proof (optional)

| Field | Detail |
| --- | --- |
| **Screen** | Terminal with **large font**; bounded `curl` / `Invoke-WebRequest` only |
| **Action** | Worker and MCP `/healthz` + `/readyz` → **200** |
| **When** | Technical proof gallery or README — not required in main video |

### MCP outage recovery (optional)

| Field | Detail |
| --- | --- |
| **Action** | Stop MCP → worker `/readyz` → **503** → restart MCP → **200** without worker restart |
| **When** | Separate clip only — see [shot-list](shot-list.md) `mcp-recovery-optional.png` |

---

## Recording layout guidance

| Setting | Guidance |
| --- | --- |
| Slack zoom | **125–150%** where labels remain readable |
| Workspace chrome | Hide switcher where possible; crop unrelated channels |
| Frame | Status header, lifecycle ID (PROD-*), and evidence links in view |
| **Never show** | `.env`, tokens, `printenv`, Authorization headers, private channels |
| Notifications | Disabled |
| Channel naming | Prefer synthetic names (e.g. `#truthexpiry-demo`) |
| Playback | No extreme speed-up that obscures labels |

---

<a id="latency-handling"></a>

## Latency handling

| Situation | Action |
| --- | --- |
| Brief pause (&lt; 10 s) | Optional: “Live RTS and extraction in progress.” |
| 10–20 s | Wait silently with loading status visible |
| &gt; max wait for scene | **Retake** — do not splice another query’s output |
| Edit in post | Cut dead air only — **never** replace Slack body text |

---

<a id="backup-mode-disclosure"></a>

## Backup-mode disclosure

Read **before** showing product output if not on `live` profile.

### Backup A (`backup-a`)

> “For this backup take, Slack search and lifecycle validation are **live**, while claim extraction is running in the **deterministic fake adapter**. Labels still come from lifecycle evidence.”

### Backup B (`backup-b`)

> “This is the **repository fallback path** showing the deterministic pipeline and acceptance tests—not a live Slack interaction.”

---

## Per-scene quick reference

| Scene | Query | Expected outcome | Lifecycle ID |
| --- | --- | --- | --- |
| 1 | Is report export available on the Starter plan? | SUPERSEDED | PROD-482 |
| 2 | Is report export disabled on the Starter plan? | CURRENT | PROD-482 |
| 3 | Tell me about report export on the Starter plan. | Guidance — no validity label | — |
| 4 | Is the API rate limit 100 requests for Starter? | SUPERSEDED | PROD-511 |
| 5 | Is report export available on the Starter plan? (×2, before/after GitHub label or JSON edit) | SUPERSEDED → CURRENT | PROD-482 |

---

## Truthfulness rules (non-negotiable)

- No edited Slack output presented as live.
- Lifecycle authority edits only as part of documented Scene 5 (GitHub label edit on camera, MCP JSON hot-reload, or disclosed).
- No fake extractor presented as OpenAI without Backup A disclosure.
- No private Slack content on screen.
- No silent profile switching.

Live acceptance remains **unsigned** until completed in [live-acceptance.md](live-acceptance.md).
