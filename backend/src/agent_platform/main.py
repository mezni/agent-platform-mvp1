from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from agent_platform.api.router import api_router
from agent_platform.application.runtime.execution_runtime import (
    ExecutionRuntimeService,
)
from agent_platform.application.runtime.execution_worker import (
    ExecutionWorker,
)
from agent_platform.application.runtime.worker_lifecycle import (
    WorkerLifecycle,
)
from agent_platform.application.runtime.worker_runner import (
    ExecutionWorkerRunner,
)
from agent_platform.config import get_settings
from agent_platform.infrastructure.messaging.memory.execution_queue import (
    InMemoryExecutionQueue,
)
from agent_platform.infrastructure.persistence.memory.execution_repository import (
    InMemoryExecutionRepository,
)
from agent_platform.infrastructure.runtime.deterministic_engine import (
    DeterministicExecutionEngine,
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

# Runtime components
execution_repository = InMemoryExecutionRepository()
execution_queue = InMemoryExecutionQueue()

runtime = ExecutionRuntimeService(
    execution_repository=execution_repository,
    engine=DeterministicExecutionEngine(),
)

worker = ExecutionWorker(
    queue=execution_queue,
    runtime=runtime,
)

runner = ExecutionWorkerRunner(worker)
worker_lifecycle = WorkerLifecycle(runner)

app.state.execution_repository = execution_repository
app.state.execution_queue = execution_queue
app.state.worker_lifecycle = worker_lifecycle


# Lifecycle hooks
@app.on_event("startup")
async def startup_event() -> None:
    worker_lifecycle.start()


@app.on_event("shutdown")
async def shutdown_event() -> None:
    worker_lifecycle.stop()


app.include_router(api_router)


@app.get("/", tags=["Root"])
async def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "documentation": "/docs",
    }
