from __future__ import annotations

import logging

from adapters.github_lifecycle.client import GitHubLifecycleClient
from adapters.github_lifecycle.errors import (
    GitHubLifecycleResponseError,
    GitHubLifecycleTransportError,
)
from adapters.github_lifecycle.mapper import map_issue_to_record
from truthexpiry.models.claim import ClaimKey
from truthexpiry.models.evidence import LifecycleRecord
from truthexpiry.ports.lifecycle import LifecycleEvidenceUnavailableError

_logger = logging.getLogger(__name__)


class GitHubLifecycleEvidenceAdapter:
    """Lifecycle evidence adapter backed by GitHub Issues labels."""

    def __init__(
        self,
        *,
        repository: str,
        auth_token: str,
        api_url: str = "https://api.github.com",
        timeout_seconds: float = 10.0,
        client: GitHubLifecycleClient | None = None,
    ) -> None:
        self._repository = repository
        self._auth_token = auth_token
        self._api_url = api_url
        self._timeout_seconds = timeout_seconds
        self._client = client or GitHubLifecycleClient(
            repository=repository,
            auth_token=auth_token,
            api_url=api_url,
            timeout_seconds=timeout_seconds,
        )

    @property
    def repository(self) -> str:
        return self._repository

    def fetch_records(self, key: ClaimKey) -> list[LifecycleRecord]:
        try:
            issues = self._client.fetch_issues()
        except (GitHubLifecycleTransportError, GitHubLifecycleResponseError) as exc:
            raise LifecycleEvidenceUnavailableError(
                "Authoritative lifecycle evidence is currently unavailable."
            ) from exc

        records: list[LifecycleRecord] = []
        skipped = 0
        for issue in issues:
            try:
                record = map_issue_to_record(issue, expected_key=key)
            except GitHubLifecycleResponseError:
                # One malformed issue must not poison every other record
                # for this claim key; skip it and keep valid evidence.
                skipped += 1
                continue
            if record is not None:
                records.append(record)
        if skipped:
            _logger.warning(
                "Skipped GitHub lifecycle issues with malformed te:* metadata",
                extra={
                    "event": "github_lifecycle_issue_skipped",
                    "skipped_count": skipped,
                },
            )
        records.sort(key=lambda record: (record.effective_date, record.record_id))
        return records
