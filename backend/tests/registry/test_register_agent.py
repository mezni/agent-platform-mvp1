import pytest
from agent_platform.application.registry.commands import RegisterAgentCommand
from agent_platform.application.registry.service import AgentAlreadyExistsError
from agent_platform.domain.enums import AgentStatus


def test_register_agent(registry, tenant_id, team_id, owner_id, definition_path):
    agent = registry.register(
        RegisterAgentCommand(
            tenant_id=tenant_id,
            team_id=team_id,
            owner_id=owner_id,
            definition_path=str(definition_path),
        )
    )

    assert agent.slug == "code-review"
    assert agent.status == AgentStatus.ACTIVE


def test_register_agent_creates_initial_version(
    registry,
    repository,
    tenant_id,
    team_id,
    owner_id,
    definition_path,
):
    agent = registry.register(
        RegisterAgentCommand(
            tenant_id=tenant_id,
            team_id=team_id,
            owner_id=owner_id,
            definition_path=str(definition_path),
        )
    )

    versions = repository.get_versions(agent.id)

    assert len(versions) == 1
    assert versions[0].version == "1.0.0"
    assert len(versions[0].definition_hash) == 64


def test_duplicate_agent_slug_is_rejected(
    registry,
    tenant_id,
    team_id,
    owner_id,
    definition_path,
):
    command = RegisterAgentCommand(
        tenant_id=tenant_id,
        team_id=team_id,
        owner_id=owner_id,
        definition_path=str(definition_path),
    )

    registry.register(command)

    with pytest.raises(AgentAlreadyExistsError):
        registry.register(command)
