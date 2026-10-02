"""Entrypoint for the FastAPI server.

This module is the entrypoint for the FastAPI app.
It read configurations from environment variables, mount routers of all modules and start the uvicorn server.
"""

import uvicorn
from fastapi import FastAPI

from app import auth_router
from core.config import app_config

app = FastAPI()

app.include_router(auth_router)

if __name__ == "__main__":
    uvicorn.run("main:app", port=app_config.uvicorn_port)
