from pathlib import Path

from banking.ia.rag.corpus_loader import MAX_CHARS, carregar_trechos, criar_indice
from banking.ia.rag.indice import Indice, Trecho

TRECHOS = [
    Trecho(documento="a", secao="Agro", texto="Concentração de crédito no agro exige teto."),
    Trecho(documento="a", secao="Prazo", texto="Prazos seguem a safra."),
    Trecho(documento="b", secao="Glossário", texto="Inadimplência é medida em pontos-base."),
    Trecho(documento="b", secao="Outro", texto="Crédito crédito crédito agro concentração."),
]


def test_ca1_corpus_real_dividido_em_trechos() -> None:
    trechos = carregar_trechos()
    assert len({t.documento for t in trechos}) >= 4
    assert trechos and all(len(t.texto) <= MAX_CHARS for t in trechos)
    assert all(t.secao and t.texto for t in trechos)


def test_ca1_secao_longa_e_fatiada(tmp_path: Path) -> None:
    par = "palavra " * 60  # ~480 chars
    (tmp_path / "x.md").write_text(f"# T\n\n## S\n\n{par}\n\n{par}\n\n{'y' * 2000}\n")
    trechos = carregar_trechos(tmp_path)
    assert len(trechos) >= 4
    assert all(len(t.texto) <= MAX_CHARS and t.secao == "S" for t in trechos)


def test_ca2_recuperar_ordenado_e_limitado() -> None:
    r = Indice(TRECHOS).recuperar("concentração de crédito no agro", k=2)
    assert len(r) == 2
    assert all(t.documento and t.secao and t.texto for t in r)
    assert Indice(TRECHOS).recuperar("concentração de crédito no agro", k=10)[0].secao == "Agro"


def test_ca2_corpus_real() -> None:
    r = criar_indice().recuperar("concentração de crédito no agro", k=4)
    assert 1 <= len(r) <= 4


def test_ca3_sintaxe_especial_e_tratada_como_termos() -> None:
    idx = Indice(TRECHOS)
    for q in ['"', "*", "agro AND", "NEAR(agro crédito)", "( )", 'agro" OR "x', "col:agro"]:
        idx.recuperar(q)  # não levanta
    assert idx.recuperar("AND") == []  # operador vira termo literal, sem casar
    assert idx.recuperar("") == []
    assert idx.recuperar('" * ( )') == []


def test_ca4_acentos_e_caixa() -> None:
    idx = Indice(TRECHOS)
    assert idx.recuperar("CONCENTRACAO")[0].documento in {"a", "b"}
    assert {t.texto for t in idx.recuperar("inadimplencia")} == {TRECHOS[2].texto}
    assert idx.recuperar("INADIMPLÊNCIA") == idx.recuperar("inadimplencia")
