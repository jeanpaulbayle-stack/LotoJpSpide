"""Reads and writes for the ``grids`` table."""

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models.grids import Grid


async def create_grid(
    session: AsyncSession, *, participant_id: int, numbers: list[int], chance_number: int
) -> Grid:
    grid = Grid(participant_id=participant_id, numbers=numbers, chance_number=chance_number)
    session.add(grid)
    await session.commit()
    await session.refresh(grid)
    return grid


async def get_grid(session: AsyncSession, grid_id: int) -> Grid | None:
    return await session.get(Grid, grid_id)


async def list_grids(session: AsyncSession, *, participant_id: int | None = None) -> list[Grid]:
    statement = select(Grid).order_by(Grid.created_at.desc(), Grid.id.desc())
    if participant_id is not None:
        statement = statement.where(Grid.participant_id == participant_id)
    rows = (await session.execute(statement)).scalars()
    return list(rows)


async def delete_grid(session: AsyncSession, grid: Grid) -> None:
    await session.delete(grid)
    await session.commit()


async def delete_grids_of_participant(session: AsyncSession, participant_id: int) -> None:
    await session.execute(delete(Grid).where(Grid.participant_id == participant_id))
