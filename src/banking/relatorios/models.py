from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column

from banking.db import Base


class Execucao(Base):
    """Trilha de cada pedido de relatório (quem/quando/custo). Sem dado pessoal."""

    __tablename__ = "execucao"
    __table_args__ = (
        CheckConstraint("estado IN ('em_andamento','concluido','falhou')", name="estado_valido"),
    )

    id: Mapped[str] = mapped_column(primary_key=True)  # UUID4
    chave_idempotencia: Mapped[str] = mapped_column(unique=True)
    tema: Mapped[str]
    estado: Mapped[str]
    motivo_falha: Mapped[str | None]
    tokens: Mapped[int] = mapped_column(default=0)
    buscas_web: Mapped[int] = mapped_column(default=0)
    trace_id: Mapped[str | None]
    request_id: Mapped[str | None]
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    concluido_em: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Relatorio(Base):
    """Rascunho gerado; sempre `rascunho` (revisão humana obrigatória)."""

    __tablename__ = "relatorio"
    __table_args__ = (CheckConstraint("status = 'rascunho'", name="status_rascunho"),)

    id: Mapped[str] = mapped_column(primary_key=True)  # UUID4
    execucao_id: Mapped[str] = mapped_column(ForeignKey("execucao.id"), unique=True)
    conteudo_markdown: Mapped[str] = mapped_column(Text)
    fontes_json: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(default="rascunho")
    criado_em: Mapped[datetime] = mapped_column(DateTime(timezone=True))
