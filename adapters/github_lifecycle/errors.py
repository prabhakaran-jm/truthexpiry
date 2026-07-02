class GitHubLifecycleTransportError(RuntimeError):
    """Raised when GitHub API transport fails."""


class GitHubLifecycleResponseError(RuntimeError):
    """Raised when GitHub API response is invalid."""
