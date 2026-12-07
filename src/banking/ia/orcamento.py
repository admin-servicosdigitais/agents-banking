"""Orçamento por execução: tetos de tokens, buscas web e passos (thread-safe)."""

import threading
from typing import Literal

Recurso = Literal["tokens", "buscas_web", "passos"]


class LimiteExcedido(Exception):
    """Levantada quando o consumo ultrapassa o teto do recurso."""

    def __init__(self, recurso: Recurso) -> None:
        super().__init__(f"limite excedido: {recurso}")
        self.recurso = recurso


class Orcamento:
    """O consumo é somado sem bloquear; a chamada *seguinte* falha se o teto foi ultrapassado.

    Tokens só são conhecidos após a resposta, então o estouro é detectado na próxima
    chamada (ver `verificar_tokens`). Buscas e passos falham ao tentar exceder o teto.
    """

    def __init__(self, max_tokens: int, max_buscas_web: int, max_passos: int) -> None:
        if min(max_tokens, max_buscas_web, max_passos) <= 0:
            raise ValueError("tetos do orçamento devem ser > 0")
        self.max_tokens = max_tokens
        self.max_buscas_web = max_buscas_web
        self.max_passos = max_passos
        self.tokens = 0
        self.buscas_web = 0
        self.passos = 0
        self._lock = threading.Lock()

    def verificar_tokens(self) -> None:
        """Chamar antes de cada chamada ao LLM."""
        with self._lock:
            if self.tokens > self.max_tokens:
                raise LimiteExcedido("tokens")

    def consumir_tokens(self, n: int) -> None:
        """Soma `n` tokens (sem levantar: o custo já foi incorrido)."""
        with self._lock:
            self.tokens += n

    def consumir_busca(self) -> None:
        with self._lock:
            if self.buscas_web + 1 > self.max_buscas_web:
                raise LimiteExcedido("buscas_web")
            self.buscas_web += 1

    def consumir_passo(self) -> None:
        with self._lock:
            if self.passos + 1 > self.max_passos:
                raise LimiteExcedido("passos")
            self.passos += 1
