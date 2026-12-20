from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.dependencies.db import db_dependency
from app.dependencies.redis import redis_manager
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await db_dependency.close()
    await redis_manager.close()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(users_router)
