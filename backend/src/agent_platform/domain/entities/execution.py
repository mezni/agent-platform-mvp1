from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from agent_platform.domain.entities.agent import utc_now
from agent_platform.domain.enums import ExecutionStatus
from agent_platform.domain.exceptions import InvalidExecutionTransitionError


@dataclass(slots=True)
class Execution:
    tenant_id: UUID
    team_id: UUID
    agent_id: UUID
    agent_version_id: UUID
    requested_by: UUID
    task: str
    id: UUID = field(default_factory=uuid4)
    status: ExecutionStatus = ExecutionStatus.QUEUED
    created_at: datetime = field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    failure_reason: str | None = None

    def __post_init__(self) -> None:
        if self.created_at.tzinfo is None:
            raise InvalidExecutionTransitionError(
                "Execution created_at must be timezone-aware."
            )

        if not self.task or not self.task.strip():
            raise InvalidExecutionTransitionError("Execution task cannot be empty.")

        if len(self.task) > 10_000:
            raise InvalidExecutionTransitionError(
                "Execution task cannot exceed 10000 characters."
            )

        self.task = self.task.strip()

    def start(self) -> None:
        if self.status != ExecutionStatus.QUEUED:
            raise InvalidExecutionTransitionError(
                f"Cannot start execution from status: {self.status.value}"
            )

        self.status = ExecutionStatus.RUNNING
        self.started_at = utc_now()

    def succeed(self) -> None:
        if self.status != ExecutionStatus.RUNNING:
            raise InvalidExecutionTransitionError(
                f"Cannot complete execution from status: {self.status.value}"
            )

        self.status = ExecutionStatus.SUCCEEDED
        self.completed_at = utc_now()

    def fail(self, reason: str) -> None:
        if self.status not in {
            ExecutionStatus.QUEUED,
            ExecutionStatus.RUNNING,
        }:
            raise InvalidExecutionTransitionError(
                f"Cannot fail execution from status: {self.status.value}"
            )

        if not reason or not reason.strip():
            raise InvalidExecutionTransitionError("Failure reason cannot be empty.")

        self.status = ExecutionStatus.FAILED
        self.failure_reason = reason.strip()[:2000]
        self.completed_at = utc_now()

    def cancel(self) -> None:
        if self.status not in {
            ExecutionStatus.QUEUED,
            ExecutionStatus.RUNNING,
        }:
            raise InvalidExecutionTransitionError(
                f"Cannot cancel execution from status: {self.status.value}"
            )

        self.status = ExecutionStatus.CANCELLED
        self.completed_at = utc_now()
