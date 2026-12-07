from typing import Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError


class Settings(BaseSettings):
    """Configuração lida de variáveis de ambiente (e .env). Falha ao subir se inválida."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: Literal["local", "dev", "prod"] = "local"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    database_url: str = "sqlite:///./data/banking.db"

    # IA (f2-us2): chave opcional — sem ela a aplicação sobe com a feature desligada.
    anthropic_api_key: SecretStr | None = None
    llm_model_coordenador: str = Field("claude-sonnet-5-5", min_length=1)
    llm_model_agente: str = Field("claude-haiku-5-5", min_length=1)
    llm_timeout_s: float = Field(60, gt=0)
    llm_max_retries: int = Field(2, ge=0, le=2)
    limite_tokens_execucao: int = Field(50_000, gt=0)
    limite_buscas_web: int = Field(5, gt=0)
    limite_passos_grafo: int = Field(20, gt=0)

    # Observabilidade (f2-us7): desligada por padrão; conteúdo (prompts/respostas) nunca em prod.
    langfuse_enabled: bool = False
    langfuse_host: str = "http://localhost:3000"
    langfuse_public_key: str | None = None
    langfuse_secret_key: SecretStr | None = None
    langfuse_capture_content: bool = False
    langfuse_flush_timeout_s: float = Field(3, gt=0)

    # Relatórios (f2-us8): desligada por padrão.
    relatorios_habilitado: bool = False
    relatorios_max_concorrentes: int = Field(2, gt=0)

    @model_validator(mode="after")
    def _sem_conteudo_em_prod(self) -> "Settings":
        if self.app_env == "prod" and self.langfuse_capture_content:
            raise ValueError("LANGFUSE_CAPTURE_CONTENT=true é proibido com APP_ENV=prod")
        return self

    @field_validator("database_url")
    @classmethod
    def _valid_database_url(cls, v: str) -> str:
        try:
            make_url(v)
        except ArgumentError as exc:
            raise ValueError("DATABASE_URL inválida") from exc
        return v


def get_settings() -> Settings:
    return Settings()
