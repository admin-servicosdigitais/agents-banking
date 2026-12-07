"""Carrega o corpus Markdown e divide em trechos por seção (`## `), com teto de tamanho."""

import re
from pathlib import Path

from banking.ia.rag.indice import Indice, Trecho

CORPUS_DIR = Path(__file__).resolve().parent.parent / "corpus"
MAX_CHARS = 800

_SECAO = re.compile(r"^#{1,2} +(.+?) *$", re.MULTILINE)


def _fatiar(texto: str) -> list[str]:
    """Quebra por parágrafos até ~MAX_CHARS; parágrafo maior que o teto é cortado."""
    pedacos: list[str] = []
    atual = ""
    for par in (p.strip() for p in texto.split("\n\n")):
        if not par:
            continue
        while len(par) > MAX_CHARS:
            corte = par.rfind(" ", 0, MAX_CHARS)
            corte = corte if corte > 0 else MAX_CHARS
            if atual:
                pedacos.append(atual)
                atual = ""
            pedacos.append(par[:corte].strip())
            par = par[corte:].strip()
        if atual and len(atual) + 2 + len(par) > MAX_CHARS:
            pedacos.append(atual)
            atual = par
        else:
            atual = f"{atual}\n\n{par}" if atual else par
    if atual:
        pedacos.append(atual)
    return pedacos


def carregar_trechos(diretorio: Path = CORPUS_DIR) -> list[Trecho]:
    trechos: list[Trecho] = []
    for arq in sorted(diretorio.glob("*.md")):
        md = arq.read_text(encoding="utf-8")
        marcas = list(_SECAO.finditer(md))
        for i, m in enumerate(marcas):
            fim = marcas[i + 1].start() if i + 1 < len(marcas) else len(md)
            for pedaco in _fatiar(md[m.end() : fim]):
                trechos.append(Trecho(documento=arq.stem, secao=m.group(1), texto=pedaco))
    return trechos


def criar_indice(diretorio: Path = CORPUS_DIR) -> Indice:
    return Indice(carregar_trechos(diretorio))
