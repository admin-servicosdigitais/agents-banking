import threading
import time
from typing import Any

from fastapi.testclient import TestClient

from banking.ia.agentes.analisador import Fonte
from banking.ia.estado import ResultadoFluxo
from banking.ia.orcamento import LimiteExcedido, Orcamento


def fluxo_ok(
    tema: str, orcamento: Orcamento, callbacks: list[Any], metadata: dict[str, str]
) -> ResultadoFluxo:
    return ResultadoFluxo(
        relatorio="## Resumo\nok",
        fontes=[Fonte(id="N1", tipo="noticia", rotulo="x", url="https://e.com")],
        passos=4,
        tokens=123,
        buscas=2,
    )


def fluxo_limite(*_: Any) -> ResultadoFluxo:
    raise LimiteExcedido("tokens")


def fluxo_erro(*_: Any) -> ResultadoFluxo:
    raise RuntimeError("segredo interno /etc/passwd")


def esperar_estado(client: TestClient, execucao_id: str, timeout: float = 5) -> dict[str, Any]:
    fim = time.monotonic() + timeout
    while time.monotonic() < fim:
        corpo: dict[str, Any] = client.get(f"/relatorios/{execucao_id}").json()
        if corpo["estado"] != "em_andamento":
            return corpo
        time.sleep(0.02)
    raise AssertionError("execução não terminou")


class Portao:
    """Executor falso que bloqueia até ser liberado (testa concorrência)."""

    def __init__(self) -> None:
        self.evento = threading.Event()

    def __call__(self, *args: Any) -> ResultadoFluxo:
        self.evento.wait(5)
        return fluxo_ok(*args)
