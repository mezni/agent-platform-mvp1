from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class CreateExecutionCommand:
    agent_id: UUID
    agent_version_id: UUID
