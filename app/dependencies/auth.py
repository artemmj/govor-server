from typing import Annotated

from fastapi import status, HTTPException, Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

# from app.dependencies.redis import RedisDependency
from app.handlers.jwt import JwtTokenHandler

bearer_scheme = HTTPBearer(auto_error=False)


async def get_auth_user_from_request(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    jwt_handler: JwtTokenHandler = Depends(),
    # redis: RedisDependency = Depends(),
) -> str:
    """Получить по jwt токену id аутентифицированного пользователя."""

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Токен не найден.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    decoded_token = await jwt_handler.decode_access_token(credentials.credentials)

    # TODO: check token in redis, get user from db

    user_id = decoded_token.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Некорректный токен.",
        )
    return user_id


GetAuthorizedUserDep = Annotated[str, Depends(get_auth_user_from_request)]
