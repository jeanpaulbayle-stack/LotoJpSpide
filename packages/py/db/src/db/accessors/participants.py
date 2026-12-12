"""Reads and writes for the ``participants`` table."""

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models.grids import Grid
from db.models.participants import Participant


async def create_participant(session: AsyncSession, *, name: str) -> Participant:
    participant = Participant(name=name)
    session.add(participant)
    await session.commit()
    await session.refresh(participant)
    return participant


async def list_participants(session: AsyncSession) -> list[tuple[Participant, int]]:
    """Every participant with how many grids they play, newest first."""
    statement = (
        select(Participant, func.count(Grid.id))
        .outerjoin(Grid, Grid.participant_id == Participant.id)
        .group_by(Participant.id)
        .order_by(Participant.created_at.desc(), Participant.id.desc())
    )
    rows = (await session.execute(statement)).all()
    return [(participant, count) for participant, count in rows]


async def get_participant(session: AsyncSession, participant_id: int) -> Participant | None:
    return await session.get(Participant, participant_id)


async def rename_participant(session: AsyncSession, participant: Participant, *, name: str) -> Participant:
    participant.name = name
    session.add(participant)
    await session.commit()
    await session.refresh(participant)
    return participant


async def delete_participant(session: AsyncSession, participant: Participant) -> None:
    await session.execute(delete(Grid).where(Grid.participant_id == participant.id))
    await session.delete(participant)
    await session.commit()
