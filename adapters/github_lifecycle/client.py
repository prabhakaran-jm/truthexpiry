from __future__ import annotations

import json
from urllib import error, parse, request

from adapters.github_lifecycle.errors import (
    GitHubLifecycleResponseError,
    GitHubLifecycleTransportError,
)


class GitHubLifecycleClient:
    """Minimal GitHub REST client for lifecycle issue metadata."""

    def __init__(
        self,
        *,
        repository: str,
        auth_token: str,
        api_url: str = "https://api.github.com",
        timeout_seconds: float = 10.0,
    ) -> None:
        self._repository = repository
        self._auth_token = auth_token
        self._api_url = api_url.rstrip("/")
        self._timeout_seconds = timeout_seconds

    _PER_PAGE = 100
    _MAX_PAGES = 10

    def fetch_issues(self) -> list[dict[str, object]]:
        issues: list[dict[str, object]] = []
        for page in range(1, self._MAX_PAGES + 1):
            query = parse.urlencode(
                {
                    "state": "all",
                    "per_page": str(self._PER_PAGE),
                    "page": str(page),
                }
            )
            batch = self._request_json_list(f"/repos/{self._repository}/issues?{query}")
            issues.extend(batch)
            if len(batch) < self._PER_PAGE:
                break
        return issues

    def create_issue(
        self,
        *,
        title: str,
        body: str,
        labels: list[str],
    ) -> dict[str, object]:
        payload = json.dumps({"title": title, "body": body, "labels": labels}).encode(
            "utf-8"
        )
        return self._request_json_object(
            f"/repos/{self._repository}/issues",
            method="POST",
            data=payload,
        )

    def _request_json_list(self, path: str) -> list[dict[str, object]]:
        payload = self._request_json(path)
        if not isinstance(payload, list):
            raise GitHubLifecycleResponseError(
                "GitHub lifecycle response must be a JSON array."
            )
        return [item for item in payload if isinstance(item, dict)]

    def _request_json_object(
        self, path: str, *, method: str, data: bytes
    ) -> dict[str, object]:
        payload = self._request_json(path, method=method, data=data)
        if not isinstance(payload, dict):
            raise GitHubLifecycleResponseError(
                "GitHub lifecycle response must be a JSON object."
            )
        return payload

    def _request_json(
        self,
        path: str,
        *,
        method: str = "GET",
        data: bytes | None = None,
    ) -> object:
        url = f"{self._api_url}{path}"
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self._auth_token}",
            "User-Agent": "truthexpiry-github-lifecycle-adapter",
            "X-GitHub-Api-Version": "2022-11-28",
        }
        if data is not None:
            headers["Content-Type"] = "application/json"
        req = request.Request(url, headers=headers, method=method, data=data)
        try:
            with request.urlopen(req, timeout=self._timeout_seconds) as resp:
                raw = resp.read().decode("utf-8")
        except error.HTTPError as exc:
            raise GitHubLifecycleTransportError(
                f"GitHub lifecycle request failed with HTTP {exc.code}."
            ) from exc
        except error.URLError as exc:
            raise GitHubLifecycleTransportError(
                "GitHub lifecycle request could not reach the API."
            ) from exc

        if not raw:
            return {}
        try:
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise GitHubLifecycleResponseError(
                "GitHub lifecycle response was not valid JSON."
            ) from exc
