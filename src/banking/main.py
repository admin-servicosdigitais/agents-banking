from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError

from banking.config import get_settings
from banking.db import make_engine
from banking.hello import router as hello_router
from banking.logging import configure_logging
from banking.middleware import correlation_middleware
from banking.relatorios import rotas as relatorios
from banking.relatorios import servico


def create_app() -> FastAPI:
    settings = get_settings()  # fail fast: configuração inválida impede a subida
    configure_logging(settings)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if settings.relatorios_habilitado:
            servico.recuperar_orfas(app.state.engine)  # CA8
        yield

    app = FastAPI(title="Banking", lifespan=lifespan)
    app.middleware("http")(correlation_middleware)
    app.include_router(hello_router)
    if settings.relatorios_habilitado:  # feature flag: desligada => rotas não existem (404)
        engine = make_engine()
        app.state.engine = engine
        app.state.concorrencia = servico.Concorrencia(settings.relatorios_max_concorrentes)
        app.state.executor = servico.criar_executor_padrao(engine)
        app.add_exception_handler(relatorios.ErroApi, relatorios.tratar_erro_api)
        app.add_exception_handler(RequestValidationError, relatorios.tratar_validacao)
        app.include_router(relatorios.router)
    return app


app = create_app()
