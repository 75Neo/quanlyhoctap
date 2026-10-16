"""Compatibility entrypoint for running the FastAPI server from backend/."""

import uvicorn
from app.core.config import app_config
from app.main import app

__all__ = ["app"]

if __name__ == "__main__":
    uvicorn.run("main:app", port=app_config.uvicorn_port)
