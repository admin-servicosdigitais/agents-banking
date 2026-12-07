from alembic import context

from banking.db import Base, make_engine
from banking.relatorios import models as _relatorios_models  # noqa: F401
from banking.setorial import models  # noqa: F401  (registra as tabelas no metadata)

target_metadata = Base.metadata


def run_migrations_online() -> None:
    engine = make_engine()  # usa DATABASE_URL
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
