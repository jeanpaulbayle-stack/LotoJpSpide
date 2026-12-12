"""Draws: draw once, list the history, read one draw with its results."""

from fastapi import APIRouter, HTTPException
from sqlmodel import select

import api.loto as loto
from api.routers.api.v1 import Session
from api.schemas import DrawRead, GridResult
from db.accessors import draws as draws_accessor
from db.accessors import grids as grids_accessor
from db.models.draws import Draw
from db.models.participants import Participant

router = APIRouter()


async def grid_results(session: Session, draw: Draw) -> list[GridResult]:
    """Every grid's outcome against one draw, computed at read time from the stored rows."""
    participants = (await session.execute(select(Participant))).scalars()
    names = {participant.id: participant.name for participant in participants}
    results = []
    for grid in await grids_accessor.list_grids(session):
        results.append(
            GridResult(
                grid_id=grid.id,
                participant_name=names.get(grid.participant_id, "?"),
                numbers=grid.numbers,
                chance_number=grid.chance_number,
                matches=len(set(grid.numbers) & set(draw.numbers)),
                chance_matched=grid.chance_number == draw.chance_number,
                rank=loto.rank_grid(grid.numbers, grid.chance_number, draw.numbers, draw.chance_number),
            )
        )
    return results


def draw_read(draw: Draw, results: list[GridResult]) -> DrawRead:
    return DrawRead(
        id=draw.id,
        numbers=draw.numbers,
        chance_number=draw.chance_number,
        created_at=draw.created_at,
        results=results,
    )


@router.post("", operation_id="create_draw", summary="Draw a new loto grid and record it", response_model=DrawRead)
async def create_draw(session: Session) -> DrawRead:
    numbers, chance_number = loto.draw_grid()
    draw = await draws_accessor.create_draw(session, numbers=numbers, chance_number=chance_number)
    return draw_read(draw, await grid_results(session, draw))


@router.get("", operation_id="list_draws", summary="The latest draws, newest first", response_model=list[DrawRead])
async def list_draws(session: Session) -> list[DrawRead]:
    draws = await draws_accessor.list_draws(session)
    return [draw_read(draw, await grid_results(session, draw)) for draw in draws]


@router.get(
    "/{draw_id}",
    operation_id="get_draw",
    summary="One draw and its results",
    response_model=DrawRead,
    responses={404: {"description": "Unknown draw"}},
)
async def get_draw(draw_id: int, session: Session) -> DrawRead:
    draw = await draws_accessor.get_draw(session, draw_id)
    if draw is None:
        raise HTTPException(status_code=404, detail="Tirage inconnu.")
    return draw_read(draw, await grid_results(session, draw))
