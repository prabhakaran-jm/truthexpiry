#!/usr/bin/env python3
"""Create GitHub Issues with TruthExpiry lifecycle labels from the canonical dataset."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from dotenv import load_dotenv  # noqa: E402

from adapters.github_lifecycle.client import GitHubLifecycleClient  # noqa: E402
from adapters.github_lifecycle.mapper import (  # noqa: E402
    build_issue_body,
    build_issue_labels,
    build_issue_title,
    demo_core_record_ids,
)

load_dotenv(dotenv_path=_REPO_ROOT / ".env", override=False)

_DEFAULT_DATASET = _REPO_ROOT / "lifecycle_mcp/data/lifecycle_records.json"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Create GitHub Issues with te:* lifecycle labels for TruthExpiry demos."
        ),
    )
    parser.add_argument(
        "--repo",
        default=os.environ.get("TRUTH_EXPIRY_GITHUB_LIFECYCLE_REPO"),
        help="GitHub repository in owner/name form (default: env TRUTH_EXPIRY_GITHUB_LIFECYCLE_REPO).",
    )
    parser.add_argument(
        "--dataset",
        type=Path,
        default=_DEFAULT_DATASET,
        help="Lifecycle JSON dataset path (default: lifecycle_mcp/data/lifecycle_records.json).",
    )
    parser.add_argument(
        "--demo-core",
        action="store_true",
        help="Seed only the four hero demo records (PROD-481/482/510/511).",
    )
    parser.add_argument(
        "--record-id",
        action="append",
        default=[],
        help="Seed a specific record ID (repeatable).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print planned issues without calling GitHub.",
    )
    parser.add_argument(
        "--delay-seconds",
        type=float,
        default=1.0,
        help="Pause between issue creates to avoid rate limits (default: 1.0).",
    )
    return parser


def _load_records(dataset_path: Path) -> list[dict[str, object]]:
    payload = json.loads(dataset_path.read_text(encoding="utf-8"))
    records = payload.get("records")
    if not isinstance(records, list):
        raise ValueError("dataset records must be a list")
    return [record for record in records if isinstance(record, dict)]


def _select_records(
    records: list[dict[str, object]],
    *,
    demo_core: bool,
    record_ids: list[str],
) -> list[dict[str, object]]:
    if record_ids:
        wanted = {record_id.strip() for record_id in record_ids if record_id.strip()}
        selected = [
            record for record in records if str(record.get("record_id", "")) in wanted
        ]
        missing = wanted - {str(record.get("record_id", "")) for record in selected}
        if missing:
            raise ValueError(
                f"record IDs not found in dataset: {', '.join(sorted(missing))}"
            )
        return selected
    if demo_core:
        core = demo_core_record_ids()
        return [
            record for record in records if str(record.get("record_id", "")) in core
        ]
    return records


def _record_scope(record: dict[str, object]) -> dict[str, str]:
    scope_obj = record.get("scope")
    if not isinstance(scope_obj, dict):
        raise ValueError(f"record {record.get('record_id')} has invalid scope")
    scope: dict[str, str] = {}
    for key, value in scope_obj.items():
        scope[str(key)] = str(value)
    return scope


def seed_github_lifecycle_issues(
    *,
    client: GitHubLifecycleClient,
    records: list[dict[str, object]],
    dry_run: bool,
    delay_seconds: float,
) -> list[str]:
    created: list[str] = []
    for index, record in enumerate(records):
        record_id = str(record["record_id"])
        entity = str(record["entity"])
        attribute = str(record["attribute"])
        scope = _record_scope(record)
        value = str(record["value"])
        state = str(record["state"])
        effective_date = str(record["effective_date"])
        supersedes = record.get("supersedes_record_id")
        supersedes_record_id = str(supersedes) if supersedes not in (None, "") else None
        title = build_issue_title(
            record_id=record_id,
            entity=entity,
            attribute=attribute,
            scope=scope,
        )
        body = build_issue_body(
            record_id=record_id,
            entity=entity,
            attribute=attribute,
            scope=scope,
            value=value,
            state=state,
            effective_date=effective_date,
            supersedes_record_id=supersedes_record_id,
        )
        labels = build_issue_labels(
            record_id=record_id,
            entity=entity,
            attribute=attribute,
            scope=scope,
            value=value,
            state=state,
            effective_date=effective_date,
            supersedes_record_id=supersedes_record_id,
        )
        if dry_run:
            print(f"[dry-run] {record_id}: {title}")
            print(f"  labels={labels}")
            created.append(record_id)
            continue
        response = client.create_issue(title=title, body=body, labels=labels)
        issue_number = response.get("number")
        created.append(record_id)
        print(f"created {record_id} -> issue #{issue_number}")
        if index + 1 < len(records) and delay_seconds > 0:
            time.sleep(delay_seconds)
    return created


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if not args.repo:
        parser.error("--repo or TRUTH_EXPIRY_GITHUB_LIFECYCLE_REPO is required")

    token = os.environ.get("TRUTH_EXPIRY_GITHUB_TOKEN", "").strip()
    if not token and not args.dry_run:
        print("TRUTH_EXPIRY_GITHUB_TOKEN is required", file=sys.stderr)
        return 2

    try:
        records = _select_records(
            _load_records(args.dataset),
            demo_core=args.demo_core,
            record_ids=args.record_id,
        )
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    if not records:
        print("No lifecycle records selected.", file=sys.stderr)
        return 2

    api_url = os.environ.get(
        "TRUTH_EXPIRY_GITHUB_LIFECYCLE_API_URL", "https://api.github.com"
    )
    client = GitHubLifecycleClient(
        repository=args.repo,
        auth_token=token or "dry-run-token",
        api_url=api_url,
    )

    try:
        created = seed_github_lifecycle_issues(
            client=client,
            records=records,
            dry_run=args.dry_run,
            delay_seconds=args.delay_seconds,
        )
    except Exception as exc:
        print(
            f"Failed to create GitHub lifecycle issues: {exc.__class__.__name__}",
            file=sys.stderr,
        )
        return 2

    if args.dry_run:
        print(f"Dry run complete: {len(created)} issue(s) planned.")
    else:
        print(f"Created {len(created)} GitHub lifecycle issue(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
