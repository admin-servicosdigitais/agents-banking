import pytest
from pydantic import ValidationError

from banking.config import Settings
from banking.ia import observabilidade as obs


def _limpar(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(obs, "_cliente", None)


def test_mask_omite_conteudo_e_mantem_metadados() -> None:  # CA4
    saida = obs.mask_conteudo(
        data={
            "messages": [{"content": "segredo"}],
            "tema": "texto",
            "tokens": 10,
            "request_id": "r1",
        }
    )
    assert saida == {"messages": "[omitido]", "tema": "[omitido]", "tokens": 10, "request_id": "r1"}
    assert obs.mask_conteudo(data="resposta do modelo") == "[omitido]"


def test_trace_id_deterministico() -> None:  # CA3
    a = obs.trace_id_de("req-1")
    assert a == obs.trace_id_de("req-1") != obs.trace_id_de("req-2")
    assert len(a) == 32
    assert obs.metadados("r", "e") == {"request_id": "r", "execucao_id": "e"}


def test_prod_com_captura_de_conteudo_nao_sobe() -> None:  # CA5
    with pytest.raises(ValidationError):
        Settings(app_env="prod", langfuse_capture_content=True, _env_file=None)
    Settings(app_env="dev", langfuse_capture_content=True, _env_file=None)


def test_desligado_retorna_vazio(monkeypatch: pytest.MonkeyPatch) -> None:  # CA6
    monkeypatch.delenv("LANGFUSE_ENABLED", raising=False)
    monkeypatch.setattr(obs, "get_settings", lambda: Settings(_env_file=None))
    assert obs.criar_callbacks("r", "e") == []


def test_falha_na_criacao_nao_propaga(monkeypatch: pytest.MonkeyPatch) -> None:  # CA6
    _limpar(monkeypatch)
    cfg = Settings(
        langfuse_enabled=True, langfuse_public_key="pk", langfuse_secret_key="sk", _env_file=None
    )
    monkeypatch.setattr(obs, "get_settings", lambda: cfg)

    def quebra(_: Settings) -> None:
        raise RuntimeError("langfuse fora")

    monkeypatch.setattr(obs, "_obter_cliente", quebra)
    assert obs.criar_callbacks("r", "e") == []


def test_sem_chaves_retorna_vazio(monkeypatch: pytest.MonkeyPatch) -> None:  # CA6
    cfg = Settings(langfuse_enabled=True, _env_file=None)
    monkeypatch.setattr(obs, "get_settings", lambda: cfg)
    assert obs.criar_callbacks("r", "e") == []


def test_flush_lento_nao_bloqueia(monkeypatch: pytest.MonkeyPatch) -> None:  # CA7
    import time

    class Lento:
        def flush(self) -> None:
            time.sleep(2)

    monkeypatch.setattr(obs, "_cliente", Lento())
    inicio = time.monotonic()
    obs.descarregar(0.1)
    assert time.monotonic() - inicio < 1
