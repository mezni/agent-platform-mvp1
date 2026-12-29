from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class RegisterAgentCommand:
    tenant_id: UUID
    team_id: UUID
    owner_id: UUID
    definition_path: str


@dataclass(frozen=True, slots=True)
class RegisterAgentVersionCommand:
    tenant_id: UUID
    agent_id: UUID
    created_by: UUID
    definition_path: str


@dataclass(frozen=True, slots=True)
class ChangeAgentStatusCommand:
    tenant_id: UUID
    agent_id: UUID
    action: str
