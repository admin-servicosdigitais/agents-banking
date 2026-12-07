from sqlalchemy import CheckConstraint, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from banking.db import Base


class MetricaSetorial(Base):
    """Métrica agregada por setor/mês. Sem dado pessoal; sem ponto flutuante.

    Dinheiro em centavos (BRL implícito); taxa em pontos-base.
    """

    __tablename__ = "metrica_setorial"
    __table_args__ = (
        UniqueConstraint("setor", "periodo"),
        CheckConstraint(
            "periodo GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]' "
            "AND CAST(substr(periodo, 6, 2) AS INTEGER) BETWEEN 1 AND 12",
            name="periodo_formato",
        ),
        # piso de agregação contra reidentificação
        CheckConstraint("qtd_clientes >= 5", name="qtd_clientes_minimo"),
        CheckConstraint("exposicao_total_centavos >= 0", name="exposicao_nao_negativa"),
        CheckConstraint("inadimplencia_bps BETWEEN 0 AND 10000", name="inadimplencia_faixa"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    setor: Mapped[str]
    periodo: Mapped[str]
    qtd_clientes: Mapped[int]
    exposicao_total_centavos: Mapped[int]
    inadimplencia_bps: Mapped[int]
