from __future__ import annotations

from adapters.github_lifecycle.client import GitHubLifecycleClient


def _client() -> GitHubLifecycleClient:
    return GitHubLifecycleClient(repository="owner/repo", auth_token="token")


def test_fetch_issues_returns_single_page_without_extra_requests(monkeypatch) -> None:
    client = _client()
    requested_paths: list[str] = []

    def _fake_request(path: str) -> list[dict[str, object]]:
        requested_paths.append(path)
        return [{"number": 1}]

    monkeypatch.setattr(client, "_request_json_list", _fake_request)

    issues = client.fetch_issues()

    assert issues == [{"number": 1}]
    assert len(requested_paths) == 1
    assert "page=1" in requested_paths[0]


def test_fetch_issues_paginates_until_short_page(monkeypatch) -> None:
    client = _client()
    full_page = [{"number": index} for index in range(GitHubLifecycleClient._PER_PAGE)]
    pages = [full_page, full_page, [{"number": 999}]]
    requested_paths: list[str] = []

    def _fake_request(path: str) -> list[dict[str, object]]:
        requested_paths.append(path)
        return pages[len(requested_paths) - 1]

    monkeypatch.setattr(client, "_request_json_list", _fake_request)

    issues = client.fetch_issues()

    assert len(issues) == 2 * GitHubLifecycleClient._PER_PAGE + 1
    assert len(requested_paths) == 3
    assert "page=3" in requested_paths[2]


def test_fetch_issues_stops_at_max_pages(monkeypatch) -> None:
    client = _client()
    full_page = [{"number": index} for index in range(GitHubLifecycleClient._PER_PAGE)]
    requested_paths: list[str] = []

    def _fake_request(path: str) -> list[dict[str, object]]:
        requested_paths.append(path)
        return full_page

    monkeypatch.setattr(client, "_request_json_list", _fake_request)

    issues = client.fetch_issues()

    assert len(requested_paths) == GitHubLifecycleClient._MAX_PAGES
    assert len(issues) == GitHubLifecycleClient._MAX_PAGES * len(full_page)
