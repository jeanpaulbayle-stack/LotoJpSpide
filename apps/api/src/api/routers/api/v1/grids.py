"""Grids: list a participant's grids, add one (picked or random), remove one."""

from fastapi import APIRouter, HTTPException

import api.loto as loto
from api.routers.api.v1 import Session
from api.schemas import GridCreate, GridRead
from db.accessors import grids as grids_accessor
from db.accessors import participants as participants_accessor
from db.models.grids import Grid

router = APIRouter()


def grid_read(grid: Grid) -> GridRead:
    return GridRead(
        id=grid.id,
        participant_id=grid.participant_id,
        numbers=grid.numbers,
        chance_number=grid.chance_number,
        created_at=grid.created_at,
    )


@router.get("", operation_id="list_grids", summary="Every grid, newest first, optionally one participant's", response_model=list[GridRead])
async def list_grids(session: Session, participant_id: int | None = None) -> list[GridRead]:
    grids = await grids_accessor.list_grids(session, participant_id=participant_id)
    return [grid_read(grid) for grid in grids]


@router.post(
    "",
    operation_id="create_grid",
    summary="Add a grid for a participant; `random: true` draws one",
    response_model=GridRead,
    status_code=201,
    responses={404: {"description": "Unknown participant"}, 422: {"description": "A grid that breaks the rules"}},
)
async def create_grid(body: GridCreate, session: Session) -> GridRead:
    if await participants_accessor.get_participant(session, body.participant_id) is None:
        raise HTTPException(status_code=404, detail="Participant inconnu.")
    if body.random:
        numbers, chance_number = loto.draw_grid()
    else:
        if body.numbers is None or body.chance_number is None:
            raise HTTPException(status_code=422, detail="Fournissez les numéros, ou `random: true`.")
        try:
            loto.validate_grid(body.numbers, body.chance_number)
        except ValueError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        numbers, chance_number = sorted(body.numbers), body.chance_number
    grid = await grids_accessor.create_grid(
        session, participant_id=body.participant_id, numbers=numbers, chance_number=chance_number
    )
    return grid_read(grid)


@router.delete(
    "/{grid_id}",
    operation_id="delete_grid",
    summary="Remove a grid",
    status_code=204,
    responses={404: {"description": "Unknown grid"}},
)
async def delete_grid(grid_id: int, session: Session) -> None:
    grid = await grids_accessor.get_grid(session, grid_id)
    if grid is None:
        raise HTTPException(status_code=404, detail="Grille inconnue.")
    await grids_accessor.delete_grid(session, grid)
