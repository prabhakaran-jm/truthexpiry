"""Tests for GitHub lifecycle issue seeding script."""

from __future__ import annotations

from unittest.mock import MagicMock

from scripts.seed_github_lifecycle_issues import seed_github_lifecycle_issues


def test_seed_github_lifecycle_issues_dry_run_does_not_call_github() -> None:
    client = MagicMock()
    records = [
        {
            "record_id": "PROD-482",
            "entity": "report_export",
            "attribute": "availability",
            "scope": {"plan": "starter", "region": "global"},
            "value": "disabled",
            "state": "SHIPPED",
            "effective_date": "2026-05-12",
            "supersedes_record_id": "PROD-481",
        }
    ]
    created = seed_github_lifecycle_issues(
        client=client,
        records=records,
        dry_run=True,
        delay_seconds=0,
    )
    assert created == ["PROD-482"]
    client.create_issue.assert_not_called()
