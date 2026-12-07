from fastapi import FastAPI

from banking.config import get_settings


def create_app() -> FastAPI:
    get_settings()  # fail fast: configuração inválida impede a subida
    return FastAPI(title="Banking")


app = create_app()
