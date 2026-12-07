from fastapi import FastAPI

from banking.config import get_settings
from banking.hello import router as hello_router
from banking.logging import configure_logging
from banking.middleware import correlation_middleware


def create_app() -> FastAPI:
    settings = get_settings()  # fail fast: configuração inválida impede a subida
    configure_logging(settings)
    app = FastAPI(title="Banking")
    app.middleware("http")(correlation_middleware)
    app.include_router(hello_router)
    return app


app = create_app()
