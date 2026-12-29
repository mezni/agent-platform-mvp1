from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from agent_platform.domain.enums import ExecutionStatus


class CreateExecutionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    agent_id: UUID
    agent_version_id: UUID


class ExecutionResponse(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",
    )

    id: UUID
    agent_id: UUID
    agent_version_id: UUID
    status: ExecutionStatus
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    failure_reason: str | None
