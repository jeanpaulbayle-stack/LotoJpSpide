"""A grid a participant plays: 5 distinct numbers from 1 to 49 plus a chance number from 1 to 10.

The numbers are stored sorted, however the player picked them, so comparison with a draw and
display agree everywhere.
"""

from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, JSON
from sqlmodel import Field, SQLModel


class Grid(SQLModel, table=True):
    __tablename__ = "grids"

    id: int | None = Field(default=None, primary_key=True)
    participant_id: int = Field(foreign_key="participants.id", index=True)
    numbers: list[int] = Field(sa_column=Column(JSON, nullable=False))
    chance_number: int = Field()
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(UTC),
        sa_column=Column(DateTime(timezone=True), nullable=False),
    )
