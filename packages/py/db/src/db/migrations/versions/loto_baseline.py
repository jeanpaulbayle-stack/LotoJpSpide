"""The loto tables' baseline: draws, participants and grids, one branch of its own.

The app's own revision: the tables the ``loto`` capability of this app owns. One branch per owner
keeps several heads possible without ambiguity; upgrade to ``heads``, never ``head``.
"""

import sqlalchemy as sa
from alembic import op

revision = "loto_baseline"
down_revision = None
branch_labels = ("loto",)
depends_on = None


def upgrade() -> None:
    op.create_table(
        "participants",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "grids",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("participant_id", sa.Integer(), nullable=False, index=True),
        sa.Column("numbers", sa.JSON(), nullable=False),
        sa.Column("chance_number", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["participant_id"], ["participants.id"]),
    )
    op.create_table(
        "draws",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("numbers", sa.JSON(), nullable=False),
        sa.Column("chance_number", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("draws")
    op.drop_table("grids")
    op.drop_table("participants")
