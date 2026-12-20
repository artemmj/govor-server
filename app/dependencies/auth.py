from typing import Annotated

from fastapi import status, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.dependencies.redis import RedisDep
from app.handlers.jwt import JwtTokenHandler
from app.services.session_store import SessionStore

bearer_scheme = HTTPBearer(auto_error=False)


async def get_auth_user_from_request(
    redis: RedisDep,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_handler: JwtTokenHandler = Depends(),
) -> str:

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Токен не найден.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    decoded_token = await jwt_handler.decode_access_token(credentials.credentials)

    sess_id = decoded_token.get("sid")
    session_store = SessionStore(redis)
    if not await session_store.exists(sess_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Сессия не найдена.",
        )

    sess_user_id = await session_store.get_user_id(sess_id)
    token_user_id = decoded_token.get("sub")

    if not sess_user_id or sess_user_id != token_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Некорректный токен.",
        )

    return sess_user_id


GetAuthorizedUserDep = Annotated[str, Depends(get_auth_user_from_request)]
