"""The authenticated API, version 1: every route here needs a caller token the gateway sent.

The dependency is declared once on this package and cascades to every route beneath it, so a route
cannot appear here without identity. The token is read from the request's headers, not from the
middleware-bound context: the gateway in front of a deployed app sends it, and tests can send the
same header to an app without the middleware.
"""

from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from mistralai_capabilities.apps.tokens import token_from
from sqlalchemy.ext.asyncio import AsyncSession

from db import get_session_maker


async def require_caller_token(request: Request) -> str:
    token = token_from(request.headers)
    if token is None:
        raise HTTPException(status_code=401, detail="Requête sans jeton d'appelant.")
    return token


async def get_session() -> AsyncGenerator[AsyncSession]:
    async with get_session_maker()() as session:
        yield session


Session = Annotated[AsyncSession, Depends(get_session)]

dependencies = (Depends(require_caller_token),)
