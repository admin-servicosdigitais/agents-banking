import pytest
from sqlalchemy import Engine, text

from banking.ia.tools.metricas import (
    criar_tool_metricas,
    formatar_bps,
    formatar_brl,
    sessao_somente_leitura,
)
from banking.setorial.seed import run_seed


@pytest.fixture
def seeded(engine: Engine) -> Engine:
    run_seed(engine)
    return engine


def _invoke(engine: Engine, **args: str) -> object:
    with sessao_somente_leitura(engine) as s:
        return criar_tool_metricas(s).invoke(args)


def test_formatacao() -> None:
    assert formatar_brl(123456789) == "R$ 1.234.567,89"
    assert formatar_brl(5) == "R$ 0,05"
    assert formatar_bps(325) == "3,25%"
    assert formatar_bps(5) == "0,05%"


def test_ca1_linhas_formatadas_e_fonte(seeded: Engine) -> None:
    out = _invoke(seeded, setor="agro", periodo_inicio="2025-01", periodo_fim="2025-03")
    assert isinstance(out, dict)
    linhas = out["linhas"]
    assert [m["periodo"] for m in linhas] == ["2025-01", "2025-02", "2025-03"]
    m = linhas[0]
    assert m["fonte"] == "M:agro:2025-01"
    assert m["exposicao_total"].startswith("R$ ") and "," in m["exposicao_total"]
    assert m["inadimplencia"].endswith("%")


@pytest.mark.parametrize(
    "args",
    [
        {"setor": "agro", "periodo_inicio": "2025-1", "periodo_fim": "2025-03"},
        {"setor": "agro", "periodo_inicio": "2025-13", "periodo_fim": "2025-14"},
        {"setor": "agro", "periodo_inicio": "2025-06", "periodo_fim": "2025-01"},
        {"setor": "agro", "periodo_inicio": "2023-01", "periodo_fim": "2025-01"},  # 25 meses
        {"setor": "pesca", "periodo_inicio": "2025-01", "periodo_fim": "2025-03"},
    ],
)
def test_ca2_erro_de_validacao_volta_ao_modelo(seeded: Engine, args: dict[str, str]) -> None:
    out = _invoke(seeded, **args)
    assert (isinstance(out, dict) and "erro" in out) or (isinstance(out, str) and out)


def test_ca2_limite_de_24_meses_ok_e_sem_dados(seeded: Engine) -> None:
    ok = _invoke(seeded, setor="agro", periodo_inicio="2024-01", periodo_fim="2025-12")
    assert isinstance(ok, dict) and len(ok["linhas"]) == 12
    vazio = _invoke(seeded, setor="agro", periodo_inicio="2030-01", periodo_fim="2030-03")
    assert vazio == {"linhas": []}


def test_sessao_somente_leitura_rejeita_escrita(seeded: Engine) -> None:
    with sessao_somente_leitura(seeded) as s, pytest.raises(Exception, match="readonly"):
        s.execute(text("DELETE FROM metrica_setorial"))
