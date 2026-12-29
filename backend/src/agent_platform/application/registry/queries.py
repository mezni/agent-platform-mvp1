from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class GetAgentQuery:
    tenant_id: UUID
    agent_id: UUID


@dataclass(frozen=True, slots=True)
class ListAgentsQuery:
    tenant_id: UUID
    team_id: UUID | None = None


@dataclass(frozen=True, slots=True)
class ListAgentVersionsQuery:
    tenant_id: UUID
    agent_id: UUID
