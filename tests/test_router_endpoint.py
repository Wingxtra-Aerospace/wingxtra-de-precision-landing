import json
import time

from wingxtra_pl import router_endpoint
from wingxtra_pl.config import Config
from wingxtra_pl.service import LandingService


class _Response:
    def __init__(self, body=b"[]"):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.body


def _fake_router(monkeypatch, existing):
    requests = []

    def urlopen(request, timeout):
        if isinstance(request, str):
            return _Response(json.dumps(existing).encode())
        requests.append((request.get_method(), json.loads(request.data)))
        existing[:] = json.loads(request.data)
        return _Response()

    monkeypatch.setattr(router_endpoint.urllib.request, "urlopen", urlopen)
    return requests


def test_endpoint_is_added_once_then_updated_when_the_port_changes(monkeypatch):
    existing = []
    requests = _fake_router(monkeypatch, existing)

    assert router_endpoint.register_endpoint("127.0.0.1", 14771) == "ok"
    assert router_endpoint.register_endpoint("127.0.0.1", 14771) == "ok"
    assert router_endpoint.register_endpoint("0.0.0.0", 14772) == "ok"

    assert [method for method, _ in requests] == ["POST", "PUT"]
    (endpoint,) = requests[-1][1]
    assert endpoint["name"] == "Wingxtra Precision Landing"
    assert (endpoint["connection_type"], endpoint["place"], endpoint["argument"]) == (
        "udpout",
        "127.0.0.1",
        14772,
    )


def test_missing_router_api_is_reported_not_raised(monkeypatch):
    def refuse(*_args, **_kwargs):
        raise ConnectionRefusedError()

    monkeypatch.setattr(router_endpoint.urllib.request, "urlopen", refuse)

    result = router_endpoint.register_endpoint("127.0.0.1", 14771)
    assert result.startswith("unavailable (ConnectionRefusedError)")
    assert "127.0.0.1:14771" in result


def _wait_for(predicate):
    deadline = time.monotonic() + 3
    while not predicate() and time.monotonic() < deadline:
        time.sleep(0.01)
    return predicate()


def test_service_registers_its_listen_port_and_can_leave_it_to_the_operator(tmp_path, board_data):
    from test_protocol_tracking import free_port

    calls = []
    config = Config()
    config.output.listen_port = free_port()
    (tmp_path / "config.json").write_text(config.model_dump_json())
    (tmp_path / "landing-target.json").write_text(json.dumps(board_data))
    service = LandingService(
        tmp_path, endpoint_registrar=lambda host, port: calls.append((host, port)) or "ok"
    )
    try:
        service.start()
        assert _wait_for(lambda: service.status()["router_endpoint"] == "ok")
        assert calls == [("127.0.0.1", config.output.listen_port)]

        manual = Config.model_validate(service.config.model_dump())
        manual.output.register_router_endpoint = False
        service.update_config(manual)
        assert service.status()["router_endpoint"] == "managed manually"
        assert len(calls) == 1
    finally:
        service.close()
