from __future__ import annotations

import asyncio

import uvicorn

from app.core.config import get_settings


async def main() -> None:
    """Run the FastAPI application locally."""

    settings = get_settings()
    config = uvicorn.Config(
        app="app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
        log_level=settings.log_level.lower(),
    )
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.run(main())
