"""Composition root for the FastAPI application and its runtime resources."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.config import AppConfig, app_config
from app.core.database import create_database_engine
from app.modules.auth.presentation.http import auth_router


def create_app(config: AppConfig | None = None) -> FastAPI:
    settings = config if config is not None else app_config

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        engine = create_database_engine(str(settings.database_url))
        application.state.database_engine = engine
        try:
            yield
        finally:
            engine.dispose()

    application = FastAPI(lifespan=lifespan)
    application.include_router(auth_router)
    return application


app = create_app()
