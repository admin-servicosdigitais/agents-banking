"""Fábrica de modelos de chat (Anthropic) com timeout, retries e orçamento por execução."""

import time
from typing import Any, Literal
from uuid import UUID

import structlog
from langchain_anthropic import ChatAnthropic
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import BaseMessage
from langchain_core.outputs import LLMResult

from banking.config import Settings, get_settings
from banking.ia.orcamento import Orcamento

Papel = Literal["coordenador", "agente"]

log = structlog.get_logger()


class LLMIndisponivel(RuntimeError):
    """Feature de IA desligada (sem ANTHROPIC_API_KEY)."""


class OrcamentoCallback(BaseCallbackHandler):
    """Valida o teto antes de cada chamada e soma o `usage_metadata` de cada resposta."""

    raise_error = True  # sem isso o LangChain engole a exceção do callback

    def __init__(self, orcamento: Orcamento, papel: Papel, modelo: str) -> None:
        self.orcamento = orcamento
        self.papel = papel
        self.modelo = modelo
        self._inicio: dict[UUID, float] = {}

    def on_chat_model_start(
        self,
        serialized: dict[str, Any],
        messages: list[list[BaseMessage]],
        *,
        run_id: UUID,
        **kwargs: Any,
    ) -> None:
        self.orcamento.verificar_tokens()
        self._inicio[run_id] = time.monotonic()

    def on_llm_end(self, response: LLMResult, *, run_id: UUID, **kwargs: Any) -> None:
        total = entrada = saida = 0
        for geracoes in response.generations:
            for g in geracoes:
                uso = getattr(getattr(g, "message", None), "usage_metadata", None)
                if uso:
                    entrada += uso.get("input_tokens", 0)
                    saida += uso.get("output_tokens", 0)
        total = entrada + saida
        self.orcamento.consumir_tokens(total)
        inicio = self._inicio.pop(run_id, None)
        log.info(
            "llm_chamada",
            papel=self.papel,
            modelo=self.modelo,
            tokens_entrada=entrada,
            tokens_saida=saida,
            latencia_ms=None if inicio is None else round((time.monotonic() - inicio) * 1000),
        )


def build_llm(
    papel: Papel, orcamento: Orcamento, settings: Settings | None = None
) -> BaseChatModel:
    settings = settings or get_settings()
    if settings.anthropic_api_key is None:
        raise LLMIndisponivel("ANTHROPIC_API_KEY não configurada: geração de IA desligada")
    modelo = settings.llm_model_coordenador if papel == "coordenador" else settings.llm_model_agente
    return ChatAnthropic(
        model=modelo,
        api_key=settings.anthropic_api_key,
        timeout=settings.llm_timeout_s,
        max_retries=settings.llm_max_retries,
        callbacks=[OrcamentoCallback(orcamento, papel, modelo)],
    )
