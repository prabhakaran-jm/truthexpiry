"""Tests for app startup when GitHub lifecycle source is configured."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


def test_app_skips_mcp_monitor_when_lifecycle_source_is_github(
    monkeypatch: pytest.MonkeyPatch,
):
    import app as app_module

    settings = MagicMock()
    settings.validate_runtime.return_value = None
    settings.use_fakes = False
    settings.lifecycle_source = "github"
    settings.health_host = "127.0.0.1"
    settings.health_port = 18080
    settings.metrics_enabled = False
    settings.dedup_event_ids = False
    settings.shutdown_drain_seconds = 1.0

    mock_handler = MagicMock()
    mock_app = MagicMock()
    mock_app.client = MagicMock()

    def _fake_start() -> None:
        raise KeyboardInterrupt

    mock_handler.start.side_effect = _fake_start

    with (
        patch.object(app_module, "SlackWorkerSettings") as from_env,
        patch.object(
            app_module,
            "create_slack_application",
            return_value=(mock_app, mock_handler),
        ),
        patch.object(app_module, "build_pipeline"),
        patch.object(app_module, "register_listeners"),
        patch.object(
            app_module, "start_worker_health_server", return_value=MagicMock()
        ),
        patch.object(app_module, "init_shutdown_coordinator", return_value=MagicMock()),
        patch.object(
            app_module, "SocketModeConnectionMonitor", return_value=MagicMock()
        ),
        patch.object(app_module, "McpReadinessMonitor") as monitor_cls,
        patch.object(app_module, "configure_logging"),
        patch.object(app_module, "init_metrics"),
        patch.object(app_module, "init_event_dedup_cache"),
        patch.object(app_module, "metrics_or_noop"),
        patch("dotenv.load_dotenv"),
    ):
        from_env.from_env.return_value = settings
        with pytest.raises(KeyboardInterrupt):
            app_module.main()

    monitor_cls.assert_not_called()
