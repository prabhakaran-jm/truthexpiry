from __future__ import annotations

import pytest

from adapters.github_lifecycle.adapter import GitHubLifecycleEvidenceAdapter
from adapters.github_lifecycle.errors import GitHubLifecycleTransportError
from truthexpiry.ports.lifecycle import LifecycleEvidenceUnavailableError
from truthexpiry.services.claim_key import build_claim_key


class _FakeClient:
    def __init__(self, issues: list[dict[str, object]]) -> None:
        self._issues = issues

    def fetch_issues(self) -> list[dict[str, object]]:
        return self._issues


class _FailingClient:
    def fetch_issues(self) -> list[dict[str, object]]:
        raise GitHubLifecycleTransportError("boom")


def _issue(labels: list[str]) -> dict[str, object]:
    return {"labels": [{"name": label} for label in labels]}


def test_github_adapter_maps_and_orders_records() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    adapter = GitHubLifecycleEvidenceAdapter(
        repository="owner/repo",
        auth_token="token",
        client=_FakeClient(
            [
                _issue(
                    [
                        "te:record:PROD-482",
                        "te:entity:report_export",
                        "te:attribute:availability",
                        "te:scope:plan=starter",
                        "te:scope:region=global",
                        "te:state:SHIPPED",
                        "te:value:disabled",
                        "te:effective:2026-05-12",
                        "te:supersedes:PROD-481",
                    ]
                ),
                _issue(
                    [
                        "te:record:PROD-481",
                        "te:entity:report_export",
                        "te:attribute:availability",
                        "te:scope:plan=starter",
                        "te:scope:region=global",
                        "te:state:SHIPPED",
                        "te:value:enabled",
                        "te:effective:2024-01-01",
                    ]
                ),
            ]
        ),
    )

    records = adapter.fetch_records(key)
    assert [record.record_id for record in records] == ["PROD-481", "PROD-482"]
    assert records[1].supersedes_record_id == "PROD-481"


def test_github_adapter_ignores_pull_requests_and_non_matching_scope() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    adapter = GitHubLifecycleEvidenceAdapter(
        repository="owner/repo",
        auth_token="token",
        client=_FakeClient(
            [
                {
                    "pull_request": {"url": "https://example.invalid/pr/1"},
                    "labels": [{"name": "te:record:PROD-999"}],
                },
                _issue(
                    [
                        "te:record:PROD-900",
                        "te:entity:report_export",
                        "te:attribute:availability",
                        "te:scope:plan=enterprise",
                        "te:scope:region=global",
                        "te:state:SHIPPED",
                        "te:value:disabled",
                        "te:effective:2026-05-12",
                    ]
                ),
            ]
        ),
    )
    assert adapter.fetch_records(key) == []


def test_github_adapter_ignores_issue_with_incomplete_label_set() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    adapter = GitHubLifecycleEvidenceAdapter(
        repository="owner/repo",
        auth_token="token",
        client=_FakeClient(
            [
                _issue(
                    [
                        "te:record:PROD-482",
                        "te:entity:report_export",
                        "te:attribute:availability",
                        "te:scope:plan=starter",
                        "te:scope:region=global",
                        "te:state:SHIPPED",
                        "te:value:disabled",
                        # Missing te:effective label
                    ]
                )
            ]
        ),
    )
    assert adapter.fetch_records(key) == []


def test_github_adapter_skips_malformed_issue_and_keeps_valid_records() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    valid_issue = _issue(
        [
            "te:record:PROD-482",
            "te:entity:report_export",
            "te:attribute:availability",
            "te:scope:plan=starter",
            "te:scope:region=global",
            "te:state:SHIPPED",
            "te:value:disabled",
            "te:effective:2026-05-12",
        ]
    )
    malformed_issue = _issue(
        [
            "te:record:PROD-999",
            "te:entity:report_export",
            "te:attribute:availability",
            "te:scope:plan=starter",
            "te:scope:region=global",
            "te:state:NOT_A_STATE",
            "te:value:disabled",
            "te:effective:2026-05-12",
        ]
    )
    adapter = GitHubLifecycleEvidenceAdapter(
        repository="owner/repo",
        auth_token="token",
        client=_FakeClient([malformed_issue, valid_issue]),
    )
    records = adapter.fetch_records(key)
    assert [record.record_id for record in records] == ["PROD-482"]


def test_github_adapter_fails_closed_on_transport_error() -> None:
    key = build_claim_key(
        "report_export",
        "availability",
        {"plan": "starter", "region": "global"},
    )
    adapter = GitHubLifecycleEvidenceAdapter(
        repository="owner/repo",
        auth_token="token",
        client=_FailingClient(),
    )
    with pytest.raises(LifecycleEvidenceUnavailableError):
        adapter.fetch_records(key)
