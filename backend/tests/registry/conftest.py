from pathlib import Path
from uuid import uuid4

import pytest
from agent_platform.application.registry.service import AgentRegistryService
from agent_platform.infrastructure.persistence.memory.agent_repository import (
    InMemoryAgentRepository,
)


@pytest.fixture
def tenant_id():
    return uuid4()


@pytest.fixture
def team_id():
    return uuid4()


@pytest.fixture
def owner_id():
    return uuid4()


@pytest.fixture
def repository():
    return InMemoryAgentRepository()


@pytest.fixture
def registry(repository):
    return AgentRegistryService(repository)


@pytest.fixture
def definition_path():
    return (
        Path(__file__).parents[3]
        / "environments"
        / "examples"
        / "agents"
        / "code-review"
        / "agent.yaml"
    )
