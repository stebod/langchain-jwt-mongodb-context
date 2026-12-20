from datetime import datetime, timezone

import jwt
from fastapi import Request

from config import config


class JwtSessionProvider:
    def init(self) -> None:
        if not config.jwt_secret:
            raise RuntimeError("JWT_SECRET is not set")

    def create_access_token(self, session_id: str, expires_at: datetime) -> str:
        now = datetime.now(timezone.utc)
        return jwt.encode(
            {"session_id": session_id, "iat": now, "exp": expires_at},
            config.jwt_secret,
            algorithm=config.jwt_algorithm,
        )

    def extract_session_id(self, request: Request) -> str:
        authorization = request.headers.get("Authorization", "")
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer" or not token.strip():
            raise jwt.InvalidTokenError("Missing or invalid bearer token")

        payload = jwt.decode(
            token.strip(),
            config.jwt_secret,
            algorithms=[config.jwt_algorithm],
        )
        return payload["session_id"]


jwt_session_provider = JwtSessionProvider()
