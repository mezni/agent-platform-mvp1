import builtins
import hashlib
from pathlib import Path
from uuid import UUID

from agent_platform.agent_definition import load_agent_definition
from agent_platform.application.registry.commands import (
    ChangeAgentStatusCommand,
    RegisterAgentCommand,
    RegisterAgentVersionCommand,
)
from agent_platform.application.registry.queries import (
    GetAgentQuery,
    ListAgentsQuery,
    ListAgentVersionsQuery,
)
from agent_platform.domain.entities import Agent, AgentVersion
from agent_platform.domain.exceptions import InvalidAgentError
from agent_platform.domain.repositories import AgentRepository


class AgentNotFoundError(Exception):
    pass


class AgentAlreadyExistsError(Exception):
    pass


class AgentVersionAlreadyExistsError(Exception):
    pass


class AgentRegistryService:
    def __init__(self, repository: AgentRepository) -> None:
        self._repository = repository

    def register(self, command: RegisterAgentCommand) -> Agent:
        definition = load_agent_definition(command.definition_path)

        if definition.owner_team == "":
            raise InvalidAgentError("Agent team ownership is required.")

        if self._repository.get_by_slug(command.tenant_id, definition.slug):
            raise AgentAlreadyExistsError(f"Agent '{definition.slug}' already exists.")

        agent = Agent(
            tenant_id=command.tenant_id,
            team_id=command.team_id,
            owner_id=command.owner_id,
            name=definition.name,
            slug=definition.slug,
            description=definition.description,
        )

        self._repository.add(agent)

        version = self._build_version(
            agent_id=agent.id,
            definition_path=command.definition_path,
            version=definition.version,
            created_by=command.owner_id,
        )
        self._repository.add_version(version)

        return agent

    def register_version(
        self,
        command: RegisterAgentVersionCommand,
    ) -> AgentVersion:
        agent = self._repository.get_by_id(command.tenant_id, command.agent_id)

        if agent is None:
            raise AgentNotFoundError("Agent not found.")

        definition = load_agent_definition(command.definition_path)

        if definition.slug != agent.slug:
            raise InvalidAgentError("A new version must preserve the registered agent slug.")

        existing_versions = self._repository.get_versions(agent.id)
        if any(item.version == definition.version for item in existing_versions):
            raise AgentVersionAlreadyExistsError(f"Version '{definition.version}' already exists.")

        version = self._build_version(
            agent_id=agent.id,
            definition_path=command.definition_path,
            version=definition.version,
            created_by=command.created_by,
        )

        self._repository.add_version(version)
        return version

    def get(self, query: GetAgentQuery) -> Agent:
        agent = self._repository.get_by_id(query.tenant_id, query.agent_id)

        if agent is None:
            raise AgentNotFoundError("Agent not found.")

        return agent

    def list(self, query: ListAgentsQuery) -> list[Agent]:
        return self._repository.list_by_scope(
            query.tenant_id,
            query.team_id,
        )

    def list_versions(
        self,
        query: ListAgentVersionsQuery,
    ) -> builtins.list[AgentVersion]:
        agent = self.get(GetAgentQuery(query.tenant_id, query.agent_id))
        return self._repository.get_versions(agent.id)

    def change_status(self, command: ChangeAgentStatusCommand) -> Agent:
        agent = self._repository.get_by_id(command.tenant_id, command.agent_id)

        if agent is None:
            raise AgentNotFoundError("Agent not found.")

        if command.action == "enable":
            agent.enable()
        elif command.action == "disable":
            agent.disable()
        elif command.action == "archive":
            agent.archive()
        else:
            raise ValueError(f"Unsupported agent action: {command.action}")

        return agent

    @staticmethod
    def _build_version(
        agent_id: UUID,
        definition_path: str,
        version: str,
        created_by: UUID,
    ) -> AgentVersion:
        content = Path(definition_path).read_bytes()
        definition_hash = hashlib.sha256(content).hexdigest()

        return AgentVersion(
            agent_id=agent_id,
            version=version,
            definition_hash=definition_hash,
            created_by=created_by,
        )
