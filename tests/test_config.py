import pytest
from pydantic import ValidationError

from banking.config import Settings


@pytest.fixture(autouse=True)
def _clean_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)
    monkeypatch.delenv("LOG_LEVEL", raising=False)


def test_defaults() -> None:
    s = Settings(_env_file=None)
    assert s.app_env == "local"
    assert s.log_level == "INFO"


def test_valid_values(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("LOG_LEVEL", "ERROR")
    s = Settings(_env_file=None)
    assert (s.app_env, s.log_level) == ("prod", "ERROR")


@pytest.mark.parametrize("var", ["APP_ENV", "LOG_LEVEL"])
def test_invalid_value_fails(monkeypatch: pytest.MonkeyPatch, var: str) -> None:
    monkeypatch.setenv(var, "xyz")
    with pytest.raises(ValidationError):
        Settings(_env_file=None)
