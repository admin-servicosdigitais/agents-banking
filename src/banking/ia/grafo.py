"""Grafo LangGraph (DAG): coordenador → (pesquisador ∥ contexto) → analisador."""

import re
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import structlog
from langchain_core.language_models import BaseChatModel
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from banking.config import get_settings
from banking.ia.agentes.analisador import Fonte, Insumo, RelatorioGerado, gerar_relatorio
from banking.ia.agentes.contexto import buscar_contexto
from banking.ia.agentes.coordenador import planejar
from banking.ia.agentes.pesquisador import Noticia, pesquisar_noticias
from banking.ia.estado import FluxoState, Plano, ResultadoFluxo
from banking.ia.orcamento import LimiteExcedido, Orcamento
from banking.ia.rag.indice import Indice

log = structlog.get_logger()


@dataclass
class Dependencias:
    """Recursos injetados por execução; os agentes são substituíveis (testes)."""

    llm_coordenador: BaseChatModel
    llm_agente: BaseChatModel
    session: Session
    indice: Indice
    max_buscas: int = 3
    planejar: Callable[[BaseChatModel, str], Plano] = planejar
    pesquisar: Callable[..., list[Noticia]] = pesquisar_noticias
    contexto: Callable[..., list[Insumo]] = buscar_contexto
    analisar: Callable[..., RelatorioGerado] = gerar_relatorio


def _noticia_insumo(n: Noticia) -> Insumo:
    return Insumo(fonte=Fonte(id=n.id, tipo="noticia", rotulo=n.titulo, url=n.url), texto=n.resumo)


def _marcar_indisponivel(markdown: str, secao: str) -> str:
    padrao = re.compile(rf"(^## {re.escape(secao)} *\n).*?(?=^## |\Z)", re.MULTILINE | re.DOTALL)
    return padrao.sub(lambda m: m.group(1) + "indisponível\n\n", markdown, count=1)


def construir_grafo(deps: Dependencias, orcamento: Orcamento) -> Any:
    def no(nome: str, fn: Callable[[FluxoState], dict[str, Any]]) -> Callable[..., Any]:
        def executar(state: FluxoState) -> dict[str, Any]:
            orcamento.consumir_passo()
            inicio = time.monotonic()
            saida = fn(state)
            log.info(
                "no_concluido",
                no=nome,
                duracao_ms=round((time.monotonic() - inicio) * 1000),
                tokens=orcamento.tokens,
            )
            return saida

        return executar

    def coordenador(state: FluxoState) -> dict[str, Any]:
        return {"plano": deps.planejar(deps.llm_coordenador, state["tema"])}

    def pesquisador(state: FluxoState) -> dict[str, Any]:
        try:
            noticias = deps.pesquisar(
                deps.llm_agente, orcamento, state["plano"].termos_busca, deps.max_buscas
            )
            return {"noticias": [_noticia_insumo(n) for n in noticias]}
        except LimiteExcedido:
            raise
        except Exception:
            log.warning("pesquisador_falhou", exc_info=True)
            return {"noticias": [], "avisos": ["noticias_indisponiveis"]}

    def contexto(state: FluxoState) -> dict[str, Any]:
        try:
            trechos = deps.contexto(
                deps.llm_agente, deps.indice, state["tema"], state["plano"].consultas_rag
            )
            return {"trechos": trechos}
        except LimiteExcedido:
            raise
        except Exception:
            log.warning("contexto_falhou", exc_info=True)
            return {"trechos": [], "avisos": ["contexto_indisponivel"]}

    def analisador(state: FluxoState) -> dict[str, Any]:
        setores = ", ".join(state["plano"].setores)
        r = deps.analisar(
            deps.llm_agente,
            deps.session,
            f"{state['tema']} (setores: {setores})",
            state.get("noticias", []),
            state.get("trechos", []),
        )
        md = r.markdown
        avisos = state.get("avisos", [])
        if "noticias_indisponiveis" in avisos:
            md = _marcar_indisponivel(md, "Cenário e notícias")
        if "contexto_indisponivel" in avisos:
            md = _marcar_indisponivel(md, "Contexto interno")
        return {
            "relatorio": md,
            "fontes": r.fontes,
            "fontes_incompletas": r.fontes_incompletas,
        }

    g = StateGraph(FluxoState)
    g.add_node("coordenador", no("coordenador", coordenador))
    g.add_node("pesquisador", no("pesquisador", pesquisador))
    g.add_node("contexto", no("contexto", contexto))
    g.add_node("analisador", no("analisador", analisador))
    g.add_edge(START, "coordenador")
    g.add_edge("coordenador", "pesquisador")
    g.add_edge("coordenador", "contexto")
    g.add_edge(["pesquisador", "contexto"], "analisador")  # espera os dois ramos
    g.add_edge("analisador", END)
    return g.compile()


def executar_fluxo(
    tema: str,
    orcamento: Orcamento,
    callbacks: list[Any] | None,
    deps: Dependencias,
    metadata: dict[str, str] | None = None,
) -> ResultadoFluxo:
    """Síncrona. `LimiteExcedido` (qualquer teto ou recursion limit) encerra a execução."""
    grafo = construir_grafo(deps, orcamento)
    config: dict[str, Any] = {
        "recursion_limit": get_settings().limite_passos_grafo,
        "callbacks": callbacks or [],
        "metadata": metadata or {},
    }
    try:
        final: FluxoState = grafo.invoke({"tema": tema, "avisos": []}, config)
    except GraphRecursionError as exc:
        raise LimiteExcedido("passos") from exc
    return ResultadoFluxo(
        relatorio=final["relatorio"],
        fontes=final["fontes"],
        fontes_incompletas=final["fontes_incompletas"],
        avisos=final.get("avisos", []),
        passos=orcamento.passos,
        tokens=orcamento.tokens,
        buscas=orcamento.buscas_web,
    )
