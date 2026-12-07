from datetime import UTC, datetime

from sqlalchemy import Engine

from banking.db import session_scope
from banking.relatorios.models import Execucao
from banking.relatorios.servico import recuperar_orfas


def _ex(i: str, estado: str) -> Execucao:
    return Execucao(
        id=i, chave_idempotencia=i, tema="tema", estado=estado, criado_em=datetime.now(UTC)
    )


def test_ca8_orfas_viram_falhou(engine: Engine) -> None:
    with session_scope(engine) as s:
        s.add_all([_ex("a", "em_andamento"), _ex("b", "concluido")])
    assert recuperar_orfas(engine) == 1
    with session_scope(engine) as s:
        a, b = s.get(Execucao, "a"), s.get(Execucao, "b")
        assert a and a.estado == "falhou" and a.motivo_falha == "interrompida"
        assert a.concluido_em is not None
        assert b and b.estado == "concluido"


def test_lifespan_recupera_orfas(engine: Engine, monkeypatch) -> None:  # type: ignore[no-untyped-def]
    from fastapi.testclient import TestClient

    from banking.main import create_app

    with session_scope(engine) as s:
        s.add(_ex("x", "em_andamento"))
    monkeypatch.setenv("RELATORIOS_HABILITADO", "true")
    with TestClient(create_app()) as c:
        assert c.get("/relatorios/x").json()["motivo_falha"] == "interrompida"
