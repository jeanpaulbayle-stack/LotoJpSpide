"""Participants: list them with their grid count, add one, remove one with their grids."""

from fastapi import APIRouter, HTTPException

from api.routers.api.v1 import Session
from api.schemas import ParticipantCreate, ParticipantRead
from db.accessors import participants as participants_accessor
from db.models.participants import Participant

router = APIRouter()


def participant_read(participant: Participant, grid_count: int) -> ParticipantRead:
    return ParticipantRead(
        id=participant.id, name=participant.name, created_at=participant.created_at, grid_count=grid_count
    )


@router.get("", operation_id="list_participants", summary="Every participant, newest first", response_model=list[ParticipantRead])
async def list_participants(session: Session) -> list[ParticipantRead]:
    return [participant_read(participant, count) for participant, count in await participants_accessor.list_participants(session)]


@router.post(
    "",
    operation_id="create_participant",
    summary="Add a participant",
    response_model=ParticipantRead,
    status_code=201,
)
async def create_participant(body: ParticipantCreate, session: Session) -> ParticipantRead:
    participant = await participants_accessor.create_participant(session, name=body.name)
    return participant_read(participant, 0)


@router.delete(
    "/{participant_id}",
    operation_id="delete_participant",
    summary="Remove a participant and their grids",
    status_code=204,
    responses={404: {"description": "Unknown participant"}},
)
async def delete_participant(participant_id: int, session: Session) -> None:
    participant = await participants_accessor.get_participant(session, participant_id)
    if participant is None:
        raise HTTPException(status_code=404, detail="Participant inconnu.")
    await participants_accessor.delete_participant(session, participant)
