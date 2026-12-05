from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from app.main import app


def test_lifespan_upgrade_failure_prevents_startup() -> None:
    with patch(
        "app.main.upgrade_to_head",
        side_effect=RuntimeError("migrate failed"),
    ), pytest.raises(RuntimeError, match="migrate failed"), TestClient(app) as _client:
        pass


def test_lifespan_upgrade_success_allows_health() -> None:
    with patch("app.main.upgrade_to_head") as mock_upgrade:
        with TestClient(app) as client:
            response = client.get("/health")
        mock_upgrade.assert_called_once()
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}