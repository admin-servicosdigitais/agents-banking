"""Instrumentação Langfuse: nunca derruba a execução; conteúdo omitido por padrão."""

import threading
from typing import Any

import structlog

from banking.config import Settings, get_settings

log = structlog.get_logger()

OMITIDO = "[omitido]"
# Strings preservadas mesmo sem captura de conteúdo (identificadores/metadados técnicos).
_CHAVES_SEGURAS = frozenset({"request_id", "execucao_id", "model", "ls_model_name", "ls_provider"})


def mask_conteudo(*, data: Any, **_: Any) -> Any:
    """Substitui prompts/respostas/saídas por `[omitido]`; mantém números e chaves seguras."""
    return _mascarar(data, None)


def _mascarar(valor: Any, chave: str | None) -> Any:
    if isinstance(valor, bool) or valor is None or isinstance(valor, int | float):
        return valor
    if isinstance(valor, dict):
        return {k: _mascarar(v, k if isinstance(k, str) else None) for k, v in valor.items()}
    if isinstance(valor, str) and chave in _CHAVES_SEGURAS:
        return valor
    return OMITIDO


def trace_id_de(request_id: str) -> str:
    """trace_id determinístico (32 hex) derivado do X-Request-ID."""
    from langfuse import Langfuse

    return Langfuse.create_trace_id(seed=request_id)


def metadados(request_id: str, execucao_id: str) -> dict[str, str]:
    return {"request_id": request_id, "execucao_id": execucao_id}


_cliente: Any = None
_lock = threading.Lock()


def _obter_cliente(s: Settings) -> Any:
    global _cliente
    with _lock:
        if _cliente is None:
            from langfuse import Langfuse

            assert s.langfuse_secret_key is not None
            _cliente = Langfuse(
                public_key=s.langfuse_public_key,
                secret_key=s.langfuse_secret_key.get_secret_value(),
                base_url=s.langfuse_host,
                mask=None if s.langfuse_capture_content else mask_conteudo,
                timeout=int(s.langfuse_flush_timeout_s) or 1,
            )
        return _cliente


def criar_callbacks(request_id: str, execucao_id: str) -> list[Any]:
    """Handler Langfuse da execução; lista vazia se desligado ou em qualquer falha."""
    try:
        s = get_settings()
        if not s.langfuse_enabled:
            return []
        if not s.langfuse_public_key or s.langfuse_secret_key is None:
            log.warning("langfuse_sem_chaves")
            return []
        _obter_cliente(s)
        from langfuse.langchain import CallbackHandler

        trace_id = trace_id_de(request_id)
        log.info("langfuse_trace", trace_id=trace_id, execucao_id=execucao_id)
        handler = CallbackHandler(
            public_key=s.langfuse_public_key, trace_context={"trace_id": trace_id}
        )
        handler.raise_error = False
        return [handler]
    except Exception:
        log.warning("langfuse_indisponivel", exc_info=True)
        return []


def descarregar(timeout_s: float | None = None) -> None:
    """Flush em thread daemon com timeout: não bloqueia a resposta (CA7)."""
    if _cliente is None:
        return
    espera = timeout_s if timeout_s is not None else get_settings().langfuse_flush_timeout_s

    def _flush() -> None:
        try:
            _cliente.flush()
        except Exception:
            log.warning("langfuse_flush_falhou", exc_info=True)

    t = threading.Thread(target=_flush, daemon=True)
    t.start()
    t.join(espera)
    if t.is_alive():
        log.warning("langfuse_flush_timeout", timeout_s=espera)
