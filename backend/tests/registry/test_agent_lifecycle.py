import pytest
from agent_platform.application.registry.commands import (
    ChangeAgentStatusCommand,
    RegisterAgentCommand,
)
from agent_platform.application.registry.service import AgentNotFoundError
from agent_platform.domain.enums import AgentStatus


def test_disable_agent(registry, tenant_id, team_id, owner_id, definition_path):
    agent = registry.register(
        RegisterAgentCommand(
            tenant_id=tenant_id,
            team_id=team_id,
            owner_id=owner_id,
            definition_path=str(definition_path),
        )
    )

    result = registry.change_status(ChangeAgentStatusCommand(tenant_id, agent.id, "disable"))

    assert result.status == AgentStatus.DISABLED


def test_archive_agent(registry, tenant_id, team_id, owner_id, definition_path):
    agent = registry.register(
        RegisterAgentCommand(
            tenant_id=tenant_id,
            team_id=team_id,
            owner_id=owner_id,
            definition_path=str(definition_path),
        )
    )

    result = registry.change_status(ChangeAgentStatusCommand(tenant_id, agent.id, "archive"))

    assert result.status == AgentStatus.ARCHIVED


def test_unknown_agent_cannot_be_disabled(registry, tenant_id):
    with pytest.raises(AgentNotFoundError):
        registry.change_status(
            ChangeAgentStatusCommand(tenant_id, __import__("uuid").uuid4(), "disable")
        )
