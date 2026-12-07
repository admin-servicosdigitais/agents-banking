import json
import re
from typing import Annotated, Any

import structlog
from fastapi import APIRouter, BackgroundTasks, Header, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints

from banking.relatorios import servico

log = structlog.get_logger("relatorios")

router = APIRouter()
_CHAVE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
RETRY_AFTER_S = "30"


class ErroApi(Exception):
    def __init__(
        self, status: int, codigo: str, mensagem: str, headers: dict[str, str] | None = None
    ):
        self.status, self.codigo, self.mensagem, self.headers = status, codigo, mensagem, headers


def erro_resposta(
    status: int, codigo: str, mensagem: str, headers: dict[str, str] | None = None
) -> JSONResponse:
    return JSONResponse({"erro": codigo, "mensagem": mensagem}, status_code=status, headers=headers)


async def tratar_erro_api(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, ErroApi)
    return erro_resposta(exc.status, exc.codigo, exc.mensagem, exc.headers)


async def tratar_validacao(_: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, RequestValidationError)
    campos = sorted(
        {".".join(str(p) for p in e["loc"][1:]) or str(e["loc"][0]) for e in exc.errors()}
    )
    return erro_resposta(422, "validacao", f"entrada inválida: {', '.join(campos)}")


class NovoRelatorio(BaseModel):
    tema: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=200)]


@router.post("/relatorios", status_code=202)
def criar_relatorio(
    corpo: NovoRelatorio,
    request: Request,
    tarefas: BackgroundTasks,
    response: Response,
    idempotency_key: Annotated[str | None, Header()] = None,
) -> dict[str, Any]:
    if idempotency_key is None or not _CHAVE.fullmatch(idempotency_key):
        raise ErroApi(422, "validacao", "Idempotency-Key ausente ou inválida")
    st = request.app.state
    request_id = structlog.contextvars.get_contextvars().get("request_id", "")
    try:
        ex, nova = servico.criar_ou_obter(
            st.engine, st.concorrencia, idempotency_key, corpo.tema, request_id
        )
    except servico.ConflitoIdempotencia:
        raise ErroApi(409, "conflito_idempotencia", "chave já usada com outro tema") from None
    except servico.LimiteConcorrencia:
        raise ErroApi(
            429,
            "limite_concorrencia",
            "muitas execuções em andamento",
            {"Retry-After": RETRY_AFTER_S},
        ) from None
    if nova:
        tarefas.add_task(
            servico.processar, st.engine, st.concorrencia, st.executor, ex.id, ex.tema, request_id
        )
    response.headers["Location"] = f"/relatorios/{ex.id}"
    return {"execucao_id": ex.id, "estado": ex.estado}


@router.get("/relatorios/{execucao_id}")
def consultar_relatorio(execucao_id: str, request: Request) -> dict[str, Any]:
    achado = servico.obter(request.app.state.engine, execucao_id)
    if achado is None:
        raise ErroApi(404, "nao_encontrado", "execução não encontrada")
    ex, rel = achado
    corpo: dict[str, Any] = {
        "execucao_id": ex.id,
        "estado": ex.estado,
        "motivo_falha": ex.motivo_falha,
        "tokens": ex.tokens,
        "buscas_web": ex.buscas_web,
    }
    if rel is not None:
        corpo["relatorio"] = {
            "conteudo_markdown": rel.conteudo_markdown,
            "fontes": json.loads(rel.fontes_json),
            "status": rel.status,
        }
    return corpo
