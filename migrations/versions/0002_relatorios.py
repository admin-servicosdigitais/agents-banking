"""cria execucao e relatorio

Revision ID: 0002
Revises: 0001
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "execucao",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("chave_idempotencia", sa.String(), nullable=False),
        sa.Column("tema", sa.String(), nullable=False),
        sa.Column("estado", sa.String(), nullable=False),
        sa.Column("motivo_falha", sa.String(), nullable=True),
        sa.Column("tokens", sa.Integer(), nullable=False),
        sa.Column("buscas_web", sa.Integer(), nullable=False),
        sa.Column("trace_id", sa.String(), nullable=True),
        sa.Column("request_id", sa.String(), nullable=True),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.Column("concluido_em", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "estado IN ('em_andamento','concluido','falhou')",
            name="ck_execucao_estado_valido",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_execucao"),
        sa.UniqueConstraint("chave_idempotencia", name="uq_execucao_chave_idempotencia"),
    )
    op.create_table(
        "relatorio",
        sa.Column("id", sa.String(), nullable=False),
        sa.Column("execucao_id", sa.String(), nullable=False),
        sa.Column("conteudo_markdown", sa.Text(), nullable=False),
        sa.Column("fontes_json", sa.Text(), nullable=False),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status = 'rascunho'", name="ck_relatorio_status_rascunho"),
        sa.ForeignKeyConstraint(
            ["execucao_id"], ["execucao.id"], name="fk_relatorio_execucao_id_execucao"
        ),
        sa.PrimaryKeyConstraint("id", name="pk_relatorio"),
        sa.UniqueConstraint("execucao_id", name="uq_relatorio_execucao_id"),
    )


def downgrade() -> None:
    op.drop_table("relatorio")
    op.drop_table("execucao")
