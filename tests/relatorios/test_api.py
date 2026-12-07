import pytest
import structlog
from apoio_relatorios import esperar_estado, fluxo_erro, fluxo_limite
from fastapi.testclient import TestClient

from banking.main import create_app

H = {"Idempotency-Key": "k1"}


def test_ca1_post_aceita_e_get_conclui(novo_client) -> None:  # type: ignore[no-untyped-def]
    c = novo_client()
    r = c.post("/relatorios", json={"tema": "agro"}, headers=H)
    assert r.status_code == 202
    corpo = r.json()
    assert corpo["estado"] == "em_andamento"
    assert r.headers["Location"] == f"/relatorios/{corpo['execucao_id']}"
    final = esperar_estado(c, corpo["execucao_id"])
    assert final["estado"] == "concluido"
    assert final["relatorio"]["status"] == "rascunho"
    assert final["relatorio"]["fontes"][0]["id"] == "N1"
    assert final["tokens"] == 123 and final["buscas_web"] == 2


def test_ca2_idempotencia(novo_client) -> None:  # type: ignore[no-untyped-def]
    chamadas = []

    def exec_(*a):  # type: ignore[no-untyped-def]
        from apoio_relatorios import fluxo_ok

        chamadas.append(1)
        return fluxo_ok(*a)

    c = novo_client(exec_)
    a = c.post("/relatorios", json={"tema": "agro"}, headers=H).json()
    esperar_estado(c, a["execucao_id"])
    b = c.post("/relatorios", json={"tema": " agro "}, headers=H)
    assert b.json()["execucao_id"] == a["execucao_id"]
    assert len(chamadas) == 1
    r = c.post("/relatorios", json={"tema": "outro tema"}, headers=H)
    assert r.status_code == 409 and r.json()["erro"] == "conflito_idempotencia"


@pytest.mark.parametrize(
    ("headers", "corpo"),
    [
        ({}, {"tema": "agro"}),
        ({"Idempotency-Key": "a b"}, {"tema": "agro"}),
        ({"Idempotency-Key": "x" * 65}, {"tema": "agro"}),
        (H, {"tema": "ab"}),
        (H, {"tema": "x" * 201}),
        (H, {}),
    ],
)
def test_ca3_validacao(novo_client, headers, corpo) -> None:  # type: ignore[no-untyped-def]
    r = novo_client().post("/relatorios", json=corpo, headers=headers)
    assert r.status_code == 422 and r.json()["erro"] == "validacao"


def test_ca4_inexistente(novo_client) -> None:  # type: ignore[no-untyped-def]
    r = novo_client().get("/relatorios/nao-existe")
    assert r.status_code == 404 and r.json()["erro"] == "nao_encontrado"


def test_ca5_desligado_por_padrao(db_url: str) -> None:
    c = TestClient(create_app())
    assert c.post("/relatorios", json={"tema": "agro"}, headers=H).status_code == 404
    assert c.get("/relatorios/x").status_code == 404


@pytest.mark.parametrize(
    ("executor", "motivo"), [(fluxo_limite, "limite_excedido"), (fluxo_erro, "erro_interno")]
)
def test_ca7_falha_sem_vazar(novo_client, executor, motivo) -> None:  # type: ignore[no-untyped-def]
    c = novo_client(executor)
    eid = c.post("/relatorios", json={"tema": "agro"}, headers=H).json()["execucao_id"]
    final = esperar_estado(c, eid)
    assert final["estado"] == "falhou" and final["motivo_falha"] == motivo
    assert "relatorio" not in final
    assert "passwd" not in str(final)


def test_ca9_logs_sem_conteudo(novo_client, capsys) -> None:  # type: ignore[no-untyped-def]
    c = novo_client()
    eid = c.post("/relatorios", json={"tema": "TEMA-SECRETO"}, headers=H).json()["execucao_id"]
    esperar_estado(c, eid)
    saida = capsys.readouterr().out
    assert "execucao_iniciada" in saida and "execucao_concluida" in saida
    assert eid in saida
    assert "TEMA-SECRETO" not in saida and "## Resumo" not in saida
    assert structlog.contextvars.get_contextvars().get("execucao_id") is None
