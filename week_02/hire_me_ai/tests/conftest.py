import pytest


@pytest.fixture(autouse=True)
def isolated_quota(tmp_path, monkeypatch):
    from app.core import rate_limit
    monkeypatch.setattr(rate_limit, "DATABASE", tmp_path / "quota.sqlite3")
