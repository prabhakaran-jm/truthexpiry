"""Tests for GitHub lifecycle label mapping helpers."""

from __future__ import annotations

from adapters.github_lifecycle.mapper import (
    build_issue_labels,
    build_issue_title,
    demo_core_record_ids,
    map_issue_to_record,
)
from truthexpiry.services.claim_key import build_claim_key


def test_build_issue_labels_include_scope_and_supersedes() -> None:
    labels = build_issue_labels(
        record_id="PROD-482",
        entity="report_export",
        attribute="availability",
        scope={"plan": "starter", "region": "global"},
        value="disabled",
        state="SHIPPED",
        effective_date="2026-05-12",
        supersedes_record_id="PROD-481",
    )
    assert "te:record:PROD-482" in labels
    assert "te:scope:plan=starter" in labels
    assert "te:scope:region=global" in labels
    assert "te:supersedes:PROD-481" in labels


def test_map_issue_to_record_round_trip_from_labels() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    issue = {
        "labels": [
            {"name": label}
            for label in build_issue_labels(
                record_id="PROD-482",
                entity="report_export",
                attribute="availability",
                scope={"plan": "starter", "region": "global"},
                value="disabled",
                state="SHIPPED",
                effective_date="2026-05-12",
                supersedes_record_id="PROD-481",
            )
        ]
    }
    record = map_issue_to_record(issue, expected_key=key)
    assert record is not None
    assert record.record_id == "PROD-482"
    assert record.value == "disabled"
    assert record.supersedes_record_id == "PROD-481"


def test_map_issue_to_record_from_body_and_title_when_labels_missing() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    issue = {
        "title": "PROD-482 — report_export availability (plan=starter, region=global)",
        "body": (
            "Synthetic lifecycle evidence for TruthExpiry demos.\n\n"
            "Record ID: PROD-482\n"
            "Value: disabled\n"
            "State: SHIPPED\n"
            "Effective date: 2026-05-12\n"
            "Supersedes: PROD-481\n"
        ),
        "labels": [],
    }
    record = map_issue_to_record(issue, expected_key=key)
    assert record is not None
    assert record.record_id == "PROD-482"
    assert record.value == "disabled"
    assert record.supersedes_record_id == "PROD-481"


def test_build_issue_title_includes_record_id() -> None:
    title = build_issue_title(
        record_id="PROD-511",
        entity="api_rate_limit",
        attribute="max_requests",
        scope={"plan": "starter", "region": "global"},
    )
    assert "PROD-511" in title
    assert "api_rate_limit" in title


def test_demo_core_record_ids_cover_hero_records() -> None:
    assert demo_core_record_ids() == frozenset(
        {"PROD-481", "PROD-482", "PROD-510", "PROD-511"}
    )
