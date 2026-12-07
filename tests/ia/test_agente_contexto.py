import re
from pathlib import Path

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from banking.ia.agentes.contexto import MAX_TRECHOS, buscar_contexto
from banking.ia.rag.corpus_loader import CORPUS_DIR
from banking.ia.rag.indice import Indice, Trecho

INDICE = Indice(
    [Trecho(documento="d", secao=f"S{i}", texto=f"agro crédito item{i}") for i in range(12)]
    + [Trecho(documento="e", secao="Z", texto="glossário de bps")]
)


def _llm(texto: str) -> GenericFakeChatModel:
    return GenericFakeChatModel(messages=iter([AIMessage(content=texto)]))


def test_ca5_limita_consultas_dedup_e_ids() -> None:
    llm = _llm("agro crédito\n- agro\n2. glossário\nquarta consulta ignorada bps")
    r = buscar_contexto(llm, INDICE, "agro")
    assert len(r) <= MAX_TRECHOS
    assert [i.fonte.id for i in r] == [f"D{n}" for n in range(1, len(r) + 1)]
    textos = [i.texto for i in r]
    assert len(textos) == len(set(textos))
    assert all(i.fonte.tipo == "documento" and " — " in i.fonte.rotulo for i in r)


def test_ca5_max_8_trechos() -> None:
    assert (
        len(
            buscar_contexto(
                _llm("item0 item1 item2 item3\nitem4 item5 item6 item7\nitem8 item9 item10 item11"),
                INDICE,
                "agro",
            )
        )
        == 8
    )


def test_ca5_resposta_vazia_usa_o_tema() -> None:
    r = buscar_contexto(_llm("  \n"), INDICE, "glossário")
    assert [i.fonte.id for i in r] == ["D1"]


def test_ca6_corpus_sem_dado_pessoal() -> None:
    padroes = [
        r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b",  # CPF
        r"\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b",  # CNPJ
        r"[\w.+-]+@[\w-]+\.[\w.]+",  # e-mail
        r"\(?\b\d{2}\)?\s?9?\d{4}-?\d{4}\b",  # telefone
    ]
    arquivos = list(Path(CORPUS_DIR).glob("*.md"))
    assert len(arquivos) >= 4
    for arq in arquivos:
        for p in padroes:
            assert not re.search(p, arq.read_text(encoding="utf-8")), (arq.name, p)
