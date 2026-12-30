from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

from starlette.requests import Request

from app.api.routes.chat import get_client_ip
from app.core import rate_limit


def test_rolling_day(monkeypatch):
    clock = SimpleNamespace(time=lambda: now)
    monkeypatch.setattr(rate_limit, "time", clock)
    now = 100000
    check = rate_limit.check_rate_limit
    assert check("a") == (True, 0)
    now += 60
    for _ in range(19):
        assert check("a") == (True, 0)
    assert check("a") == (False, 86340)
    assert check("b") == (True, 0)
    now = 186399.5
    assert check("a") == (False, 1)
    now = 186400
    assert check("a") == (True, 0)
    assert check("a") == (False, 60)


def test_concurrent_requests_share_quota():
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(rate_limit.check_rate_limit, ["same"] * 28))
    assert sum(ok for ok, _ in results) == 20


def test_client_address(monkeypatch):
    request = Request({"type": "http", "client": ("192.0.2.1", 123),
                       "headers": [(b"x-forwarded-for", b"192.0.2.3"),
                                   (b"cf-connecting-ip", b"::ffff:192.0.2.2")]})
    monkeypatch.delenv("RENDER", raising=False)
    assert get_client_ip(request) == "192.0.2.1"
    monkeypatch.setenv("RENDER", "true")
    assert get_client_ip(request) == "192.0.2.2"
