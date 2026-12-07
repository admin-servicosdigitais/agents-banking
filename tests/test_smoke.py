from fastapi import FastAPI

from banking.main import create_app


def test_app_is_created() -> None:
    assert isinstance(create_app(), FastAPI)
