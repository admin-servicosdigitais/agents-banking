import threading
import uuid

import pytest
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, LLMResult

from banking.ia.llm import OrcamentoCallback
from banking.ia.orcamento import LimiteExcedido, Orcamento


def test_tokens_estouram_na_proxima_chamada() -> None:
    o = Orcamento(max_tokens=100, max_buscas_web=1, max_passos=1)
    o.consumir_tokens(100)
    o.verificar_tokens()  # no teto ainda passa
    o.consumir_tokens(1)
    with pytest.raises(LimiteExcedido) as e:
        o.verificar_tokens()
    assert e.value.recurso == "tokens"


def test_buscas_e_passos() -> None:
    o = Orcamento(max_tokens=10, max_buscas_web=1, max_passos=2)
    o.consumir_busca()
    with pytest.raises(LimiteExcedido, match="buscas_web"):
        o.consumir_busca()
    o.consumir_passo()
    o.consumir_passo()
    with pytest.raises(LimiteExcedido, match="passos"):
        o.consumir_passo()


def test_concorrencia_nao_perde_consumo() -> None:
    o = Orcamento(max_tokens=10**9, max_buscas_web=1, max_passos=10_000)

    def trabalho() -> None:
        for _ in range(1000):
            o.consumir_tokens(1)
            o.consumir_passo()

    ts = [threading.Thread(target=trabalho) for _ in range(8)]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    assert o.tokens == 8000 and o.passos == 8000


def test_tetos_invalidos() -> None:
    with pytest.raises(ValueError):
        Orcamento(0, 1, 1)


def _resultado(entrada: int, saida: int) -> LLMResult:
    msg = AIMessage(
        content="ok",
        usage_metadata={
            "input_tokens": entrada,
            "output_tokens": saida,
            "total_tokens": entrada + saida,
        },
    )
    return LLMResult(generations=[[ChatGeneration(message=msg)]])


def test_callback_soma_entrada_e_saida() -> None:  # CA4
    o = Orcamento(max_tokens=100, max_buscas_web=1, max_passos=1)
    cb = OrcamentoCallback(o, "agente", "m")
    rid = uuid.uuid4()
    cb.on_chat_model_start({}, [[]], run_id=rid)
    cb.on_llm_end(_resultado(30, 20), run_id=rid)
    assert o.tokens == 50


def test_callback_bloqueia_chamada_apos_estouro() -> None:  # CA3
    o = Orcamento(max_tokens=10, max_buscas_web=1, max_passos=1)
    cb = OrcamentoCallback(o, "agente", "m")
    rid = uuid.uuid4()
    cb.on_chat_model_start({}, [[]], run_id=rid)
    cb.on_llm_end(_resultado(8, 8), run_id=rid)
    with pytest.raises(LimiteExcedido):
        cb.on_chat_model_start({}, [[]], run_id=uuid.uuid4())


def test_raise_error_habilitado() -> None:
    assert OrcamentoCallback.raise_error is True
