import random

import structlog
from sqlalchemy import CursorResult, Engine
from sqlalchemy.dialects.sqlite import insert

from banking.db import make_engine, session_scope
from banking.setorial.models import MetricaSetorial

log = structlog.get_logger()

SETORES = ("agro", "varejo", "industria", "servicos", "construcao", "energia")
ANO = 2025
# (qtd_clientes base, exposição base em centavos, inadimplência base em bps)
BASE = {
    "agro": (400, 90_000_000_00, 250),
    "varejo": (900, 60_000_000_00, 400),
    "industria": (350, 80_000_000_00, 300),
    "servicos": (1200, 50_000_000_00, 350),
    "construcao": (250, 70_000_000_00, 300),
    "energia": (120, 110_000_000_00, 150),
}


def gerar_linhas() -> list[dict[str, int | str]]:
    """Gera as 72 linhas sintéticas de forma determinística."""
    rng = random.Random(42)
    linhas: list[dict[str, int | str]] = []
    for setor in SETORES:
        clientes, exposicao, inad = BASE[setor]
        for mes in range(1, 13):
            exp = exposicao + rng.randint(-5, 5) * exposicao // 100
            bps = inad + rng.randint(-20, 20)
            if setor == "agro":  # sazonalidade: safra eleva exposição no 1º semestre
                exp += exposicao * (20 if 3 <= mes <= 7 else 0) // 100
            if setor == "construcao":  # inadimplência crescente
                bps += mes * 25
            linhas.append(
                {
                    "setor": setor,
                    "periodo": f"{ANO}-{mes:02d}",
                    "qtd_clientes": clientes + rng.randint(-10, 10),
                    "exposicao_total_centavos": exp,
                    "inadimplencia_bps": max(0, min(10_000, bps)),
                }
            )
    return linhas


def run_seed(engine: Engine) -> tuple[int, int]:
    """Insere o seed numa transação, ignorando conflitos. Retorna (inseridas, ignoradas)."""
    linhas = gerar_linhas()
    inseridas = 0
    with session_scope(engine) as session:
        for linha in linhas:
            stmt = (
                insert(MetricaSetorial)
                .values(**linha)
                .on_conflict_do_nothing(index_elements=["setor", "periodo"])
            )
            result: CursorResult[tuple[()]] = session.execute(stmt)  # type: ignore[assignment]
            inseridas += result.rowcount
    ignoradas = len(linhas) - inseridas
    log.info("seed_metricas_setoriais", inseridas=inseridas, ignoradas=ignoradas)
    return inseridas, ignoradas


def main() -> None:
    from banking.config import get_settings
    from banking.logging import configure_logging

    configure_logging(get_settings())
    run_seed(make_engine())
