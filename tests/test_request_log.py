import json

import pytest
from fastapi.testclient import TestClient

from banking.main import create_app

client = TestClient(create_app())


def test_request_log_fields_and_no_sensitive_data(capsys: pytest.CaptureFixture[str]) -> None:
    r = client.get("/hello", headers={"X-Request-ID": "rid-1", "Authorization": "secret"})
    out = capsys.readouterr().out
    entry = json.loads(out.strip().splitlines()[-1])
    assert entry["event"] == "request"
    assert entry["request_id"] == "rid-1"
    assert entry["method"] == "GET"
    assert entry["path"] == "/hello"
    assert entry["status"] == r.status_code == 200
    assert isinstance(entry["duration_ms"], float)
    assert entry["app_env"] == "local"
    assert "secret" not in out
    assert not {"headers", "body", "client", "ip"} & entry.keys()
