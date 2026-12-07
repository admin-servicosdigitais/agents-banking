"""Tool somente leitura `consultar_metricas_setor`.

Toda formatação (dinheiro, taxa) é feita aqui, em código: o modelo nunca faz aritmética.
"""

import re
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Literal

import structlog
from langchain_core.tools import BaseTool, StructuredTool
from pydantic import BaseModel, Field
from sqlalchemy import Engine, select, text
from sqlalchemy.orm import Session

from banking.setorial.models import MetricaSetorial

log = structlog.get_logger()

Setor = Literal["agro", "varejo", "industria", "servicos", "construcao", "energia"]
SETORES: tuple[str, ...] = ("agro", "varejo", "industria", "servicos", "construcao", "energia")
MAX_MESES = 24
_PERIODO = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class ConsultaMetricas(BaseModel):
    """Argumentos da tool (schema exposto ao modelo)."""

    setor: Setor = Field(description="Setor econômico")
    periodo_inicio: str = Field(description="Início do intervalo, formato AAAA-MM")
    periodo_fim: str = Field(description="Fim do intervalo (inclusive), formato AAAA-MM")


def formatar_brl(centavos: int) -> str:
    reais, cent = divmod(centavos, 100)
    return f"R$ {reais:,}".replace(",", ".") + f",{cent:02d}"


def formatar_bps(bps: int) -> str:
    inteiro, frac = divmod(bps, 100)
    return f"{inteiro},{frac:02d}%"


def id_fonte(setor: str, periodo: str) -> str:
    return f"M:{setor}:{periodo}"


def _meses(periodo: str) -> int:
    return int(periodo[:4]) * 12 + int(periodo[5:7])


def consultar_metricas(
    session: Session, setor: str, periodo_inicio: str, periodo_fim: str
) -> dict[str, Any]:
    """Devolve `{"linhas": [...]}` ou `{"erro": "..."}` (nunca levanta por entrada inválida)."""
    erro = _validar(setor, periodo_inicio, periodo_fim)
    if erro:
        log.info("tool_metricas_invalida", setor=setor, motivo=erro)
        return {"erro": erro}
    rows = session.scalars(
        select(MetricaSetorial)
        .where(
            MetricaSetorial.setor == setor,
            MetricaSetorial.periodo >= periodo_inicio,
            MetricaSetorial.periodo <= periodo_fim,
        )
        .order_by(MetricaSetorial.periodo)
        .limit(MAX_MESES)
    ).all()
    linhas = [
        {
            "fonte": id_fonte(r.setor, r.periodo),
            "setor": r.setor,
            "periodo": r.periodo,
            "qtd_clientes": r.qtd_clientes,
            "exposicao_total": formatar_brl(r.exposicao_total_centavos),
            "inadimplencia": formatar_bps(r.inadimplencia_bps),
        }
        for r in rows
    ]
    log.info(
        "tool_metricas",
        setor=setor,
        periodo_inicio=periodo_inicio,
        periodo_fim=periodo_fim,
        linhas=len(linhas),
    )
    return {"linhas": linhas}


def _validar(setor: str, inicio: str, fim: str) -> str | None:
    if setor not in SETORES:
        return f"setor inválido; use um de: {', '.join(SETORES)}"
    if not _PERIODO.match(inicio) or not _PERIODO.match(fim):
        return "período deve ter o formato AAAA-MM"
    if inicio > fim:
        return "periodo_inicio não pode ser posterior a periodo_fim"
    if _meses(fim) - _meses(inicio) + 1 > MAX_MESES:
        return f"intervalo máximo de {MAX_MESES} meses"
    return None


def criar_tool_metricas(session: Session) -> BaseTool:
    def consultar_metricas_setor(
        setor: Setor, periodo_inicio: str, periodo_fim: str
    ) -> dict[str, Any]:
        """Consulta métricas agregadas de um setor (clientes, exposição, inadimplência) por mês."""
        return consultar_metricas(session, setor, periodo_inicio, periodo_fim)

    return StructuredTool.from_function(
        func=consultar_metricas_setor,
        name="consultar_metricas_setor",
        args_schema=ConsultaMetricas,
        handle_validation_error=True,  # erro de schema volta ao modelo como texto
    )


@contextmanager
def sessao_somente_leitura(engine: Engine) -> Iterator[Session]:
    """Sessão que rejeita escritas no banco (SQLite: `query_only`; Postgres: READ ONLY)."""
    session = Session(engine)
    dialeto = engine.dialect.name
    try:
        if dialeto == "sqlite":
            session.execute(text("PRAGMA query_only=ON"))
        elif dialeto == "postgresql":
            session.execute(text("SET TRANSACTION READ ONLY"))
        yield session
    finally:
        if dialeto == "sqlite":
            session.rollback()
            session.execute(text("PRAGMA query_only=OFF"))
        session.rollback()
        session.close()
