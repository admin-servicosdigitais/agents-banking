from sqlalchemy import Engine, text

from banking.main import create_app
from banking.setorial.seed import run_seed

ROWS = text("SELECT * FROM metrica_setorial ORDER BY setor, periodo")


def test_ca4_seed_idempotente_e_deterministico(engine: Engine) -> None:
    assert run_seed(engine) == (72, 0)
    with engine.connect() as conn:
        first = conn.execute(ROWS).fetchall()
    assert len(first) == 72
    assert run_seed(engine) == (0, 72)
    with engine.connect() as conn:
        assert conn.execute(ROWS).fetchall() == first


def test_ca4_gerador_deterministico() -> None:
    from banking.setorial.seed import gerar_linhas

    assert gerar_linhas() == gerar_linhas()


def test_ca7_sem_float(engine: Engine) -> None:
    run_seed(engine)
    with engine.connect() as conn:
        types = conn.execute(
            text(
                "SELECT typeof(qtd_clientes), typeof(exposicao_total_centavos), "
                "typeof(inadimplencia_bps) FROM metrica_setorial"
            )
        ).fetchall()
    assert {t for row in types for t in row} == {"integer"}


def test_ca6_subida_nao_popula(engine: Engine) -> None:
    create_app()
    with engine.connect() as conn:
        assert conn.execute(text("SELECT count(*) FROM metrica_setorial")).scalar() == 0
