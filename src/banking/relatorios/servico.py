"""Criação idempotente, execução em segundo plano e recuperação de execuções."""

import json
import threading
import time
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from functools import lru_cache
from typing import Any

import structlog
from sqlalchemy import Engine, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from banking.config import get_settings
from banking.db import session_scope
from banking.ia.estado import ResultadoFluxo
from banking.ia.grafo import Dependencias, executar_fluxo
from banking.ia.llm import LLMIndisponivel, build_llm
from banking.ia.observabilidade import criar_callbacks, descarregar, metadados, trace_id_de
from banking.ia.orcamento import LimiteExcedido, Orcamento
from banking.ia.rag.corpus_loader import carregar_trechos
from banking.ia.rag.indice import Indice
from banking.relatorios.models import Execucao, Relatorio

log = structlog.get_logger("relatorios")

# (tema, orcamento, callbacks, metadata) -> resultado
Executor = Callable[[str, Orcamento, list[Any], dict[str, str]], ResultadoFluxo]


class ConflitoIdempotencia(Exception):
    pass


class LimiteConcorrencia(Exception):
    pass


class Concorrencia:
    """Limite de execuções simultâneas em memória (processo único no MVP)."""

    def __init__(self, maximo: int) -> None:
        self.maximo = maximo
        self._em_uso = 0
        self._lock = threading.Lock()

    def reservar(self) -> None:
        with self._lock:
            if self._em_uso >= self.maximo:
                raise LimiteConcorrencia
            self._em_uso += 1

    def liberar(self) -> None:
        with self._lock:
            self._em_uso = max(0, self._em_uso - 1)


def _agora() -> datetime:
    return datetime.now(UTC)


def criar_ou_obter(
    engine: Engine,
    concorrencia: Concorrencia,
    chave: str,
    tema: str,
    request_id: str,
) -> tuple[Execucao, bool]:
    """Devolve (execução, nova). Replay idempotente não consome slot nem gera custo."""
    existente = _buscar_por_chave(engine, chave)
    if existente is None:
        concorrencia.reservar()
        try:
            trace_id = _trace_id(request_id)
            nova = Execucao(
                id=str(uuid.uuid4()),
                chave_idempotencia=chave,
                tema=tema,
                estado="em_andamento",
                tokens=0,
                buscas_web=0,
                trace_id=trace_id,
                request_id=request_id,
                criado_em=_agora(),
            )
            with session_scope(engine) as s:
                s.add(nova)
            return nova, True
        except IntegrityError:  # corrida: outra requisição criou a mesma chave
            concorrencia.liberar()
            existente = _buscar_por_chave(engine, chave)
            if existente is None:
                raise
        except Exception:
            concorrencia.liberar()
            raise
    if existente.tema != tema:
        raise ConflitoIdempotencia
    return existente, False


def _buscar_por_chave(engine: Engine, chave: str) -> Execucao | None:
    with session_scope(engine) as s:
        return s.scalar(select(Execucao).where(Execucao.chave_idempotencia == chave))


def _trace_id(request_id: str) -> str | None:
    try:
        return trace_id_de(request_id)
    except Exception:
        return None


def obter(engine: Engine, execucao_id: str) -> tuple[Execucao, Relatorio | None] | None:
    with session_scope(engine) as s:
        ex = s.get(Execucao, execucao_id)
        if ex is None:
            return None
        rel = s.scalar(select(Relatorio).where(Relatorio.execucao_id == execucao_id))
        return ex, rel


def recuperar_orfas(engine: Engine) -> int:
    with session_scope(engine) as s:
        r = s.execute(
            update(Execucao)
            .where(Execucao.estado == "em_andamento")
            .values(estado="falhou", motivo_falha="interrompida", concluido_em=_agora())
        )
        n: int = r.rowcount  # type: ignore[attr-defined]
    if n:
        log.warning("execucoes_orfas_recuperadas", quantidade=n)
    return n


def _motivo(exc: BaseException) -> str:
    if isinstance(exc, LimiteExcedido):
        return "limite_excedido"
    if isinstance(exc, LLMIndisponivel):
        return "ia_indisponivel"
    return "erro_interno"


def processar(
    engine: Engine,
    concorrencia: Concorrencia,
    executor: Executor,
    execucao_id: str,
    tema: str,
    request_id: str,
) -> None:
    """Corre em threadpool (BackgroundTasks). Nunca propaga exceção."""
    s = get_settings()
    inicio = time.monotonic()
    ctx = {"execucao_id": execucao_id, "request_id": request_id}
    structlog.contextvars.bind_contextvars(**ctx)
    orcamento = Orcamento(s.limite_tokens_execucao, s.limite_buscas_web, s.limite_passos_grafo)
    try:
        log.info("execucao_iniciada")
        callbacks = criar_callbacks(request_id, execucao_id)
        resultado = executor(tema, orcamento, callbacks, metadados(request_id, execucao_id))
        agora = _agora()
        with session_scope(engine) as sess:  # relatório + estado na mesma transação
            sess.add(
                Relatorio(
                    id=str(uuid.uuid4()),
                    execucao_id=execucao_id,
                    conteudo_markdown=resultado.relatorio,
                    fontes_json=json.dumps(
                        [f.model_dump() for f in resultado.fontes], ensure_ascii=False
                    ),
                    status="rascunho",
                    criado_em=agora,
                )
            )
            _fechar(sess, execucao_id, "concluido", None, resultado.tokens, resultado.buscas)
        log.info(
            "execucao_concluida",
            duracao_ms=round((time.monotonic() - inicio) * 1000),
            tokens=resultado.tokens,
            buscas_web=resultado.buscas,
        )
    except Exception as exc:
        motivo = _motivo(exc)
        try:
            with session_scope(engine) as sess:
                _fechar(sess, execucao_id, "falhou", motivo, orcamento.tokens, orcamento.buscas_web)
        except Exception:
            log.error("execucao_falha_ao_registrar", exc_info=True)
        log.warning(
            "execucao_falhou",
            motivo=motivo,
            duracao_ms=round((time.monotonic() - inicio) * 1000),
            tokens=orcamento.tokens,
            buscas_web=orcamento.buscas_web,
            exc_info=motivo == "erro_interno",
        )
    finally:
        concorrencia.liberar()
        try:
            descarregar()
        finally:
            structlog.contextvars.unbind_contextvars(*ctx)


def _fechar(
    sess: Session, execucao_id: str, estado: str, motivo: str | None, tokens: int, buscas: int
) -> None:
    sess.execute(
        update(Execucao)
        .where(Execucao.id == execucao_id)
        .values(
            estado=estado,
            motivo_falha=motivo,
            tokens=tokens,
            buscas_web=buscas,
            concluido_em=_agora(),
        )
    )


@lru_cache(maxsize=1)
def _indice() -> Indice:
    return Indice(carregar_trechos())


def criar_executor_padrao(engine: Engine) -> Executor:
    """Executor real: monta LLMs, índice RAG e roda o grafo (US 6)."""

    def executar(
        tema: str, orcamento: Orcamento, callbacks: list[Any], metadata: dict[str, str]
    ) -> ResultadoFluxo:
        with session_scope(engine) as sess:
            deps = Dependencias(
                llm_coordenador=build_llm("coordenador", orcamento),
                llm_agente=build_llm("agente", orcamento),
                session=sess,
                indice=_indice(),
                max_buscas=get_settings().limite_buscas_web,
            )
            return executar_fluxo(tema, orcamento, callbacks, deps, metadata)

    return executar
