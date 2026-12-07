import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, inspect, text
from sqlalchemy.exc import IntegrityError

OK = {"setor": "agro", "periodo": "2025-01", "q": 10, "e": 100, "i": 300}
SQL = text(
    "INSERT INTO metrica_setorial (setor, periodo, qtd_clientes, exposicao_total_centavos, "
    "inadimplencia_bps) VALUES (:setor, :periodo, :q, :e, :i)"
)


def test_ca1_upgrade_downgrade(db_url: str) -> None:
    from banking.db import make_engine

    cfg = Config("alembic.ini")
    command.upgrade(cfg, "head")
    assert "metrica_setorial" in inspect(make_engine(db_url)).get_table_names()
    command.downgrade(cfg, "base")
    assert "metrica_setorial" not in inspect(make_engine(db_url)).get_table_names()


@pytest.mark.parametrize(
    "override",
    [
        {"i": -1},
        {"i": 10001},
        {"q": 4},
        {"e": -1},
        {"periodo": "2025-13"},
        {"periodo": "2025-00"},
        {"periodo": "25-01"},
        {"periodo": "2025-1"},
        {"periodo": "2025/01"},
    ],
)
def test_ca2_check_rejeita(engine: Engine, override: dict[str, object]) -> None:
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(SQL, {**OK, **override})


def test_ca2_valido_aceito(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(SQL, OK)


def test_ca3_unique(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(SQL, OK)
    with pytest.raises(IntegrityError), engine.begin() as conn:
        conn.execute(SQL, OK)
