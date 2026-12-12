"""One loto draw: 5 distinct numbers from 1 to 49 plus a chance number from 1 to 10, drawn once.

Results are never stored: they are computed from the grids at read time, so a draw row is only the
random outcome and when it happened.
"""

from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, JSON
from sqlmodel import Field, SQLModel


class Draw(SQLModel, table=True):
    __tablename__ = "draws"

    id: int | None = Field(default=None, primary_key=True)
    numbers: list[int] = Field(sa_column=Column(JSON, nullable=False))
    chance_number: int = Field()
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
