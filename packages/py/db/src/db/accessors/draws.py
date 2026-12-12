"""Reads and writes for the ``draws`` table."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models.draws import Draw


async def create_draw(session: AsyncSession, *, numbers: list[int], chance_number: int) -> Draw:
    draw = Draw(numbers=numbers, chance_number=chance_number)
    session.add(draw)
    await session.commit()
    await session.refresh(draw)
    return draw


async def list_draws(session: AsyncSession, *, limit: int = 50) -> list[Draw]:
    """The latest draws first."""
    rows = (
        await session.execute(select(Draw).order_by(Draw.created_at.desc(), Draw.id.desc()).limit(limit))
    ).scalars()
    return list(rows)


async def get_draw(session: AsyncSession, draw_id: int) -> Draw | None:
    return await session.get(Draw, draw_id)
