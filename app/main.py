from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.dependencies.db import db_dependency
from app.logging_config import setup_logging
from app.routers.auth import router as auth_router
from app.routers.users import router as users_router

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await db_dependency.close()


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)
app.include_router(users_router)
