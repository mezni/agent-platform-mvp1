from uuid import uuid4

import pytest
from agent_platform.application.registry.commands import RegisterAgentCommand
from agent_platform.application.registry.queries import (
    GetAgentQuery,
    ListAgentsQuery,
    ListAgentVersionsQuery,
)
from agent_platform.application.registry.service import AgentNotFoundError


def register(registry, tenant_id, team_id, owner_id, definition_path):
    return registry.register(
        RegisterAgentCommand(
            tenant_id=tenant_id,
            team_id=team_id,
            owner_id=owner_id,
            definition_path=str(definition_path),
        )
    )


def test_get_agent(registry, tenant_id, team_id, owner_id, definition_path):
    agent = register(registry, tenant_id, team_id, owner_id, definition_path)

    result = registry.get(GetAgentQuery(tenant_id, agent.id))

    assert result.id == agent.id


def test_get_agent_from_another_tenant_is_not_found(
    registry,
    tenant_id,
    team_id,
    owner_id,
    definition_path,
):
    agent = register(registry, tenant_id, team_id, owner_id, definition_path)

    with pytest.raises(AgentNotFoundError):
        registry.get(GetAgentQuery(uuid4(), agent.id))


def test_list_agents_is_tenant_scoped(
    registry,
    tenant_id,
    team_id,
    owner_id,
    definition_path,
):
    register(registry, tenant_id, team_id, owner_id, definition_path)

    result = registry.list(ListAgentsQuery(tenant_id))

    assert len(result) == 1
    assert registry.list(ListAgentsQuery(uuid4())) == []


def test_list_agents_can_be_team_scoped(
    registry,
    tenant_id,
    team_id,
    owner_id,
    definition_path,
):
    register(registry, tenant_id, team_id, owner_id, definition_path)

    assert len(registry.list(ListAgentsQuery(tenant_id, team_id))) == 1
    assert registry.list(ListAgentsQuery(tenant_id, uuid4())) == []


def test_list_agent_versions(registry, tenant_id, team_id, owner_id, definition_path):
    agent = register(registry, tenant_id, team_id, owner_id, definition_path)

    versions = registry.list_versions(ListAgentVersionsQuery(tenant_id, agent.id))

    assert len(versions) == 1
    assert versions[0].version == "1.0.0"
