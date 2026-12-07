"""O TestClient só devolve a resposta após as tarefas em segundo plano; por isso as
requisições que ficam presas no portão rodam em threads."""

import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from apoio_relatorios import Portao, esperar_estado
from fastapi.testclient import TestClient
from sqlalchemy import func, select

from banking.db import session_scope
from banking.relatorios.models import Execucao


def _post(c: TestClient, chave: str) -> Any:
    return c.post("/relatorios", json={"tema": "agro"}, headers={"Idempotency-Key": chave})


def _esperar_em_uso(c: TestClient, n: int) -> None:
    fim = time.monotonic() + 5
    while c.app.state.concorrencia._em_uso < n:  # type: ignore[attr-defined]
        assert time.monotonic() < fim, "execuções não iniciaram"
        time.sleep(0.01)


def test_mesma_chave_simultanea_cria_uma_execucao(novo_client) -> None:  # type: ignore[no-untyped-def]
    p = Portao()
    c = novo_client(p)
    with ThreadPoolExecutor(6) as pool:
        futuros = [pool.submit(_post, c, "k") for _ in range(6)]
        _esperar_em_uso(c, 1)
        time.sleep(0.2)  # deixa as demais requisições chegarem
        p.evento.set()
        respostas = [f.result() for f in futuros]
    assert {r.status_code for r in respostas} == {202}
    assert len({r.json()["execucao_id"] for r in respostas}) == 1
    with session_scope(c.app.state.engine) as s:
        assert s.scalar(select(func.count()).select_from(Execucao)) == 1


def test_ca6_limite_de_concorrentes(novo_client) -> None:  # type: ignore[no-untyped-def]
    p = Portao()
    c = novo_client(p)  # padrão: 2 concorrentes
    with ThreadPoolExecutor(2) as pool:
        futuros = [pool.submit(_post, c, f"k{i}") for i in range(2)]
        _esperar_em_uso(c, 2)
        r = _post(c, "k3")
        assert r.status_code == 429 and r.json()["erro"] == "limite_concorrencia"
        assert "Retry-After" in r.headers
        assert _post(c, "k0").status_code == 202  # replay não consome slot
        p.evento.set()
        ids = [f.result().json()["execucao_id"] for f in futuros]
    for i in ids:
        esperar_estado(c, i)
    assert _post(c, "k4").status_code == 202
