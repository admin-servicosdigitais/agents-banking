"""cria metrica_setorial

Revision ID: 0001
Revises:
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "metrica_setorial",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("setor", sa.String(), nullable=False),
        sa.Column("periodo", sa.String(), nullable=False),
        sa.Column("qtd_clientes", sa.Integer(), nullable=False),
        sa.Column("exposicao_total_centavos", sa.Integer(), nullable=False),
        sa.Column("inadimplencia_bps", sa.Integer(), nullable=False),
        sa.CheckConstraint(
            "periodo GLOB '[0-9][0-9][0-9][0-9]-[0-1][0-9]' "
            "AND CAST(substr(periodo, 6, 2) AS INTEGER) BETWEEN 1 AND 12",
            name="ck_metrica_setorial_periodo_formato",
        ),
        sa.CheckConstraint("qtd_clientes >= 5", name="ck_metrica_setorial_qtd_clientes_minimo"),
        sa.CheckConstraint(
            "exposicao_total_centavos >= 0", name="ck_metrica_setorial_exposicao_nao_negativa"
        ),
        sa.CheckConstraint(
            "inadimplencia_bps BETWEEN 0 AND 10000",
            name="ck_metrica_setorial_inadimplencia_faixa",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_metrica_setorial"),
        sa.UniqueConstraint("setor", "periodo", name="uq_metrica_setorial_setor"),
    )


def downgrade() -> None:
    op.drop_table("metrica_setorial")
