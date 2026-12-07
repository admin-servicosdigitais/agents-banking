"""Estado tipado do grafo. Campos escritos em paralelo usam reducers (sem sobrescrita)."""

import operator
from typing import Annotated, TypedDict

from pydantic import BaseModel, field_validator

from banking.ia.agentes.analisador import Fonte, Insumo
from banking.ia.tools.metricas import SETORES


class Plano(BaseModel):
    """Plano do coordenador: o que consultar. Sem tools; só delega."""

    setores: list[str]
    consultas_rag: list[str]
    termos_busca: str

    @field_validator("setores")
    @classmethod
    def _setores(cls, v: list[str]) -> list[str]:
        if not v or any(s not in SETORES for s in v):
            raise ValueError("setores inválidos")
        return v

    @field_validator("consultas_rag")
    @classmethod
    def _consultas(cls, v: list[str]) -> list[str]:
        v = [c.strip() for c in v if c.strip()]
        if not v:
            raise ValueError("consultas_rag vazio")
        return v

    @field_validator("termos_busca")
    @classmethod
    def _termos(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("termos_busca vazio")
        return v.strip()


class ResultadoFluxo(BaseModel):
    relatorio: str
    fontes: list[Fonte]
    fontes_incompletas: bool = False
    avisos: list[str] = []
    passos: int
    tokens: int
    buscas: int


class FluxoState(TypedDict, total=False):
    tema: str
    plano: Plano
    noticias: list[Insumo]
    trechos: list[Insumo]
    relatorio: str
    fontes: list[Fonte]
    fontes_incompletas: bool
    avisos: Annotated[list[str], operator.add]
