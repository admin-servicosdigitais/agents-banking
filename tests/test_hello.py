from fastapi.testclient import TestClient

from banking.main import create_app

client = TestClient(create_app())


def test_hello() -> None:
    r = client.get("/hello")
    assert r.status_code == 200
    assert r.json() == {"message": "hello world"}


def test_method_not_allowed_has_request_id() -> None:
    r = client.post("/hello")
    assert r.status_code == 405
    assert "X-Request-ID" in r.headers


def test_not_found_has_request_id() -> None:
    r = client.get("/nao-existe")
    assert r.status_code == 404
    assert "X-Request-ID" in r.headers
