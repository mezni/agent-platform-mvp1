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

    id: UUID = field(default_factory=uuid4)
    status: ExecutionStatus = ExecutionStatus.QUEUED
    created_at: datetime = field(default_factory=utc_now)
    started_at: datetime | None = None
    completed_at: datetime | None = None
    failure_reason: str | None = None

    def __post_init__(self) -> None:
        if self.created_at.tzinfo is None:
            raise InvalidExecutionTransitionError("Execution timestamp must be timezone-aware.")

    def start(self) -> None:
        self._ensure_status(ExecutionStatus.QUEUED)

        self.status = ExecutionStatus.RUNNING
        self.started_at = utc_now()

    def succeed(self) -> None:
        self._ensure_status(ExecutionStatus.RUNNING)

        self.status = ExecutionStatus.SUCCEEDED
        self.completed_at = utc_now()

    def fail(self, reason: str) -> None:
        if self.status not in {
            ExecutionStatus.QUEUED,
            ExecutionStatus.RUNNING,
        }:
            raise InvalidExecutionTransitionError(
                f"Cannot fail an execution in state '{self.status}'."
            )

        if not reason.strip():
            raise InvalidExecutionTransitionError("Failure reason cannot be empty.")

        self.status = ExecutionStatus.FAILED
        self.failure_reason = reason
        self.completed_at = utc_now()

    def cancel(self) -> None:
        if self.status not in {
            ExecutionStatus.QUEUED,
            ExecutionStatus.RUNNING,
        }:
            raise InvalidExecutionTransitionError(
                f"Cannot cancel an execution in state '{self.status}'."
            )

        self.status = ExecutionStatus.CANCELLED
        self.completed_at = utc_now()

    def _ensure_status(self, expected: ExecutionStatus) -> None:
        if self.status != expected:
            raise InvalidExecutionTransitionError(
                f"Expected state '{expected}', got '{self.status}'."
            )
