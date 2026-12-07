import uuid

import pytest
from fastapi.testclient import TestClient

from banking.main import create_app

client = TestClient(create_app())


def test_generates_uuid_when_absent() -> None:
    rid = client.get("/hello").headers["X-Request-ID"]
    assert str(uuid.UUID(rid)) == rid


def test_echoes_valid_id() -> None:
    r = client.get("/hello", headers={"X-Request-ID": "abc-123"})
    assert r.headers["X-Request-ID"] == "abc-123"


@pytest.mark.parametrize("bad", ["a b", "a\tb", "x" * 65, "id;drop", "ação"])
def test_replaces_invalid_id(bad: str) -> None:
    try:
        r = client.get("/hello", headers={"X-Request-ID": bad})
    except UnicodeEncodeError:
        pytest.skip("cabeçalho não-ASCII não é enviável pelo cliente")
    rid = r.headers["X-Request-ID"]
    assert rid != bad
    assert str(uuid.UUID(rid)) == rid
