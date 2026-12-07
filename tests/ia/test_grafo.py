import threading
from typing import Any

import pytest
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from banking.ia.agentes.analisador import Fonte, Insumo, RelatorioGerado
from banking.ia.agentes.coordenador import PlanoInvalido, planejar
from banking.ia.estado import Plano
from banking.ia.grafo import Dependencias, construir_grafo, executar_fluxo
from banking.ia.orcamento import LimiteExcedido, Orcamento
from banking.ia.rag.indice import Indice

PLANO_JSON = '{"setores": ["agro"], "consultas_rag": ["agro"], "termos_busca": "agro safra"}'
ORDEM: list[str] = []
BARREIRA = threading.Barrier(2, timeout=5)


def _fake(*textos: str) -> Any:
    return GenericFakeChatModel(messages=iter([AIMessage(content=t) for t in textos]))


def _deps(**kw: Any) -> Dependencias:
    def pesquisar(llm: Any, orc: Any, termos: str, n: int) -> list[Any]:
        ORDEM.append("pesquisador")
        return []

    def contexto(llm: Any, indice: Any, tema: str, consultas: list[str]) -> list[Insumo]:
        ORDEM.append("contexto")
        return [Insumo(fonte=Fonte(id="D1", tipo="documento", rotulo="d — s"), texto="t")]

    def analisar(llm: Any, s: Any, tema: str, noticias: list[Any], trechos: list[Any]) -> Any:
        ORDEM.append("analisador")
        md = "## Cenário e notícias\ntexto [D1]\n\n## Contexto interno\ncorpo [D1]\n"
        return RelatorioGerado(
            markdown=md, fontes=[t.fonte for t in trechos], fontes_incompletas=False
        )

    base: dict[str, Any] = {
        "llm_coordenador": _fake(PLANO_JSON),
        "llm_agente": _fake(),
        "session": None,
        "indice": Indice([]),
        "pesquisar": pesquisar,
        "contexto": contexto,
        "analisar": analisar,
    }
    base.update(kw)
    return Dependencias(**base)


def _orc(passos: int = 10) -> Orcamento:
    return Orcamento(max_tokens=1000, max_buscas_web=3, max_passos=passos)


def test_ca1_fluxo_ponta_a_ponta() -> None:
    ORDEM.clear()
    orc = _orc()
    r = executar_fluxo("agro", orc, None, _deps())
    assert ORDEM[0] in ("pesquisador", "contexto") and ORDEM[-1] == "analisador"
    assert set(ORDEM) == {"pesquisador", "contexto", "analisador"}
    assert r.passos == 4 and r.fontes[0].id == "D1" and "indisponível" not in r.relatorio


def test_ca2_plano_invalido_retenta_uma_vez() -> None:
    assert planejar(_fake("lixo", PLANO_JSON), "agro").setores == ["agro"]
    with pytest.raises(PlanoInvalido):
        planejar(_fake("lixo", '{"setores": ["x"]}'), "agro")
    with pytest.raises(ValueError):
        Plano(setores=["agro"], consultas_rag=[], termos_busca="a")


def test_ca3_paralelo_e_merge_sem_sobrescrita() -> None:
    def pesq(llm: Any, orc: Any, termos: str, n: int) -> list[Any]:
        BARREIRA.wait()  # só passa se contexto rodar ao mesmo tempo
        raise RuntimeError("x")

    def ctx(llm: Any, indice: Any, tema: str, consultas: list[str]) -> list[Insumo]:
        BARREIRA.wait()
        raise RuntimeError("y")

    r = executar_fluxo("agro", _orc(), None, _deps(pesquisar=pesq, contexto=ctx))
    assert sorted(r.avisos) == ["contexto_indisponivel", "noticias_indisponiveis"]


def test_ca4_falha_parcial_degrada_relatorio() -> None:
    def pesq(llm: Any, orc: Any, termos: str, n: int) -> list[Any]:
        raise RuntimeError("falha")

    r = executar_fluxo("agro", _orc(), None, _deps(pesquisar=pesq))
    assert "## Cenário e notícias\nindisponível" in r.relatorio
    assert "corpo [D1]" in r.relatorio


def test_ca4_falha_do_analisador_falha_execucao() -> None:
    def analisar(*a: Any) -> Any:
        raise RuntimeError("falha")

    with pytest.raises(RuntimeError):
        executar_fluxo("agro", _orc(), None, _deps(analisar=analisar))
    with pytest.raises(PlanoInvalido):
        executar_fluxo("agro", _orc(), None, _deps(llm_coordenador=_fake("a", "b")))


def test_ca5_estouro_de_passos_e_de_orcamento() -> None:
    with pytest.raises(LimiteExcedido) as e:
        executar_fluxo("agro", _orc(passos=2), None, _deps())
    assert e.value.recurso == "passos"

    def pesq(llm: Any, orc: Any, termos: str, n: int) -> list[Any]:
        orc.consumir_busca()
        raise LimiteExcedido("buscas_web")

    with pytest.raises(LimiteExcedido):  # teto não é engolido pela degradação
        executar_fluxo("agro", _orc(), None, _deps(pesquisar=pesq))


def test_ca5_recursion_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("LIMITE_PASSOS_GRAFO", "2")
    with pytest.raises(LimiteExcedido) as e:
        executar_fluxo("agro", _orc(), None, _deps())
    assert e.value.recurso == "passos"


def test_ca6_grafo_e_dag() -> None:
    g = construir_grafo(_deps(), _orc()).get_graph()
    arestas = {(e.source, e.target) for e in g.edges}
    visitado: set[str] = set()

    def ciclo(no: str, pilha: set[str]) -> bool:
        if no in pilha:
            return True
        if no in visitado:
            return False
        visitado.add(no)
        return any(ciclo(t, pilha | {no}) for s, t in arestas if s == no)

    assert not ciclo("__start__", set())
