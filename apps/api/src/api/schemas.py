"""The response and request shapes the loto API serves."""

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class ParticipantCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("Le nom ne peut pas être vide")
        return stripped


class ParticipantRead(BaseModel):
    id: int
    name: str
    created_at: datetime
    grid_count: int


class GridCreate(BaseModel):
    participant_id: int
    numbers: list[int] | None = None
    chance_number: int | None = None
    random: bool = False


class GridRead(BaseModel):
    id: int
    participant_id: int
    numbers: list[int]
    chance_number: int
    created_at: datetime


class GridResult(BaseModel):
    grid_id: int
    participant_name: str
    numbers: list[int]
    chance_number: int
    matches: int
    chance_matched: bool
    rank: int | None


class DrawRead(BaseModel):
    id: int
    numbers: list[int]
    chance_number: int
    created_at: datetime
    results: list[GridResult]
