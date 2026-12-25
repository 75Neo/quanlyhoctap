"""Compatibility entrypoint for running the FastAPI server from backend/."""

import uvicorn

from app.main import app

__all__ = ["app"]

if __name__ == "__main__":
    uvicorn.run("main:app")
