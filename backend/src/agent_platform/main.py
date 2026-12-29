from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.api.router import api_router
from agent_platform.config import get_settings
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Enterprise Agent Platform API",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)

execution_queue = InMemoryExecutionQueue()
app.state.execution_queue = execution_queue

app.include_router(api_router)


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "documentation": "/docs",
    }
