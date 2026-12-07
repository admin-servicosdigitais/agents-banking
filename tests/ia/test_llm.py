import pytest
from pydantic import ValidationError

from banking.config import Settings
from banking.ia.llm import LLMIndisponivel, build_llm
from banking.ia.orcamento import Orcamento

SEGREDO = "sk-ant-segredo-123"


@pytest.fixture(autouse=True)
def _env(monkeypatch: pytest.MonkeyPatch) -> None:
    for v in ["ANTHROPIC_API_KEY", "LLM_MODEL_COORDENADOR", "LLM_MODEL_AGENTE"]:
        monkeypatch.delenv(v, raising=False)


def _orc() -> Orcamento:
    return Orcamento(100, 1, 1)


def test_sem_chave_app_sobe_mas_fabrica_falha() -> None:  # CA1
    s = Settings(_env_file=None)
    assert s.anthropic_api_key is None
    with pytest.raises(LLMIndisponivel):
        build_llm("agente", _orc(), s)


def test_chave_nao_vaza() -> None:  # CA1
    s = Settings(_env_file=None, anthropic_api_key=SEGREDO)
    assert SEGREDO not in repr(s)
    llm = build_llm("agente", _orc(), s)
    assert SEGREDO not in repr(llm) and SEGREDO not in str(llm)


@pytest.mark.parametrize(
    ("papel", "modelo"),
    [("coordenador", "claude-sonnet-5-5"), ("agente", "claude-haiku-5-5")],
)
def test_modelos_padrao(papel: str, modelo: str) -> None:  # CA2
    s = Settings(_env_file=None, anthropic_api_key=SEGREDO)
    llm = build_llm(papel, _orc(), s)  # type: ignore[arg-type]
    assert llm.model == modelo  # type: ignore[attr-defined]
    assert llm.max_retries == 2  # type: ignore[attr-defined]
    assert llm.default_request_timeout == 60  # type: ignore[attr-defined]


@pytest.mark.parametrize(
    "campo",
    [
        {"limite_tokens_execucao": 0},
        {"limite_buscas_web": -1},
        {"limite_passos_grafo": 0},
        {"llm_model_agente": ""},
        {"llm_model_coordenador": ""},
        {"llm_max_retries": 3},
        {"llm_timeout_s": 0},
    ],
)
def test_config_invalida(campo: dict[str, object]) -> None:  # CA5
    with pytest.raises(ValidationError):
        Settings(_env_file=None, **campo)  # type: ignore[arg-type]
