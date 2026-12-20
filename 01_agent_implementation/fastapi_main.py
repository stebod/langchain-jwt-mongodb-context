import uuid
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import PlainTextResponse, StreamingResponse

from agent.agent_provider import agent_provider
from config import config
from models.session_entities import (
    InitSessionRequest,
    InitSessionResponse,
    UserRequest,
    UserSessionContext,
)
from providers.jwt_session_provider import jwt_session_provider
from providers.mongo_handler import mongo_handler

app = FastAPI()


@app.on_event("startup")
async def initialize_agent_provider() -> None:
    jwt_session_provider.init()
    await mongo_handler.ensure_session_index()
    await agent_provider.init_agent()


@app.post("/init-session", response_model=InitSessionResponse)
async def init_session(request: InitSessionRequest) -> InitSessionResponse:
    session = UserSessionContext(
        session_id=str(uuid.uuid4()),
        preferred_genres=request.preferred_genres,
        expires_at=datetime.now(timezone.utc) + timedelta(hours=config.jwt_expire_hours),
    )
    await mongo_handler.insert_session(session)
    access_token = jwt_session_provider.create_access_token(session.session_id, session.expires_at)
    return InitSessionResponse(
        access_token=access_token,
        expires_at=session.expires_at,
    )


@app.post("/stream")
async def stream_response(request: UserRequest, req: Request):
    try:
        session_id = jwt_session_provider.extract_session_id(req)
        document = await mongo_handler.find_session(session_id)
        if document is None:
            raise jwt.InvalidTokenError("Unknown session")
        user_session_context = UserSessionContext.model_validate(document)
    except (jwt.InvalidTokenError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return StreamingResponse(
        agent_provider.generate(
            request_prompt=request.prompt,
            session_context=user_session_context
        ),
        media_type="text/plain",
    )


@app.post("/complete", response_class=PlainTextResponse)
async def complete_response(request: UserRequest, req: Request) -> PlainTextResponse:
    try:
        session_id = jwt_session_provider.extract_session_id(req)
        document = await mongo_handler.find_session(session_id)
        if document is None:
            raise jwt.InvalidTokenError("Unknown session")
        user_session_context = UserSessionContext.model_validate(document)
    except (jwt.InvalidTokenError, KeyError):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized",
            headers={"WWW-Authenticate": "Bearer"},
        )

    parts: list[str] = []
    async for chunk in agent_provider.generate(
        request_prompt=request.prompt,
        session_context=user_session_context,
    ):
        parts.append(chunk)
    return PlainTextResponse("".join(parts))
