"""Índice BM25 em memória (SQLite FTS5). Interface `recuperar` estável para trocar por vetores."""

import re
import sqlite3
import threading
from collections.abc import Iterable

import structlog
from pydantic import BaseModel

log = structlog.get_logger()

_TOKEN = re.compile(r"\w+", re.UNICODE)


class Trecho(BaseModel):
    documento: str
    secao: str
    texto: str


class Indice:
    """Somente leitura após a carga; consultas serializadas por lock (conexão compartilhada)."""

    def __init__(self, trechos: Iterable[Trecho]) -> None:
        self._conn = sqlite3.connect(":memory:", check_same_thread=False)
        self._lock = threading.Lock()
        try:
            self._conn.execute(
                "CREATE VIRTUAL TABLE trechos USING fts5("
                "documento UNINDEXED, secao, texto, tokenize='unicode61 remove_diacritics 2')"
            )
        except sqlite3.OperationalError as e:
            raise RuntimeError("SQLite local sem suporte a FTS5; índice RAG indisponível") from e
        self._conn.executemany(
            "INSERT INTO trechos(documento, secao, texto) VALUES (?, ?, ?)",
            [(t.documento, t.secao, t.texto) for t in trechos],
        )
        self._conn.commit()

    def recuperar(self, consulta: str, k: int = 4) -> list[Trecho]:
        """Até `k` trechos por relevância BM25. A consulta vira termos literais unidos por OR."""
        termos = _TOKEN.findall(consulta)
        if not termos or k <= 0:
            return []
        match = " OR ".join(f'"{t}"' for t in termos)  # tokens \w+ não contêm aspas
        with self._lock:
            linhas = self._conn.execute(
                "SELECT documento, secao, texto FROM trechos WHERE trechos MATCH ? "
                "ORDER BY bm25(trechos) LIMIT ?",
                (match, k),
            ).fetchall()
        resultado = [Trecho(documento=d, secao=s, texto=t) for d, s, t in linhas]
        log.info(
            "rag_recuperar",
            trechos=len(resultado),
            documentos=sorted({t.documento for t in resultado}),
        )
        return resultado
