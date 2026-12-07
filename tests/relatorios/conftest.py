from collections.abc import Callable, Iterator

import pytest
from apoio_relatorios import fluxo_ok
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from banking.ia.estado import ResultadoFluxo
from banking.main import create_app


@pytest.fixture
def habilitar(engine: Engine, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RELATORIOS_HABILITADO", "true")


@pytest.fixture
def novo_client(habilitar: None) -> Iterator[Callable[..., TestClient]]:
    clients: list[TestClient] = []

    def fabrica(executor: Callable[..., ResultadoFluxo] = fluxo_ok) -> TestClient:
        app = create_app()
        app.state.executor = executor
        c = TestClient(app)
        c.__enter__()
        clients.append(c)
        return c

    yield fabrica
    for c in clients:
        c.__exit__(None, None, None)
