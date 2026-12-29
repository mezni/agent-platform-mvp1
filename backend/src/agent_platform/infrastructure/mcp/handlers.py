from uuid import UUID

from mcp.server import MCPServer
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError

from agent_platform.application.executions.queries import GetExecutionQuery
from agent_platform.application.executions.service import (
    ExecutionNotFoundError,
    ExecutionService,
)
from agent_platform.application.mcp_gateway.contracts import (
    AgentDetails,
    AgentSummary,
    ExecutionDetails,
    GetAgentRequest,
    GetExecutionRequest,
    InvokeAgentRequest,
    ListAgentsRequest,
)
from agent_platform.application.registry.queries import (
    GetAgentQuery,
    ListAgentsQuery,
)
from agent_platform.application.registry.service import (
    AgentNotFoundError,
    AgentRegistryService,
)
from agent_platform.infrastructure.mcp.actor_resolver import (
    ActorResolver,
    McpAuthenticationError,
)


def register_mcp_tools(
    server: MCPServer,
    registry_service: AgentRegistryService,
    execution_service: ExecutionService,
    actor_resolver: ActorResolver,
) -> None:
    """Register the Agent Platform MCP tools.

    The actor is resolved from the authenticated MCP request context.
    Identity information is never accepted as a tool argument.
    """

    def resolve_actor(ctx: Context) -> ActorContext:
        try:
            return actor_resolver(ctx)
        except McpAuthenticationError as exc:
            raise ToolError("Authentication required or identity unavailable.") from exc

    def list_agents(
        ctx: Context,
        team_id: UUID | None = None,
    ) -> list[AgentSummary]:
        """List agents available to the authenticated user."""
        request = ListAgentsRequest(team_id=team_id)
        actor = resolve_actor(ctx)

        agents = registry_service.list(
            actor,
            ListAgentsQuery(team_id=request.team_id),
        )

        return [AgentSummary.model_validate(agent, from_attributes=True) for agent in agents]

    def get_agent(
        ctx: Context,
        agent_id: UUID,
    ) -> AgentDetails:
        """Retrieve an agent accessible to the authenticated user."""
        request = GetAgentRequest(agent_id=agent_id)
        actor = resolve_actor(ctx)

        try:
            agent = registry_service.get(
                actor,
                GetAgentQuery(agent_id=request.agent_id),
            )
        except AgentNotFoundError as exc:
            raise ToolError("Agent not found or not accessible.") from exc

        return AgentDetails.model_validate(agent, from_attributes=True)

    def invoke_agent(
        ctx: Context,
        agent_id: UUID,
        agent_version_id: UUID,
        task: str,
    ) -> str:
        """Submit a task to an agent for asynchronous execution."""
        # Validate the public MCP contract, including task length and content.
        InvokeAgentRequest(
            agent_id=agent_id,
            agent_version_id=agent_version_id,
            task=task,
        )

        # Resolve identity even though execution submission is not wired yet.
        resolve_actor(ctx)

        raise ToolError(
            "Agent invocation is not available yet. "
            "Task persistence must be implemented before execution can be submitted."
        )

    def get_execution(
        ctx: Context,
        execution_id: UUID,
    ) -> ExecutionDetails:
        """Retrieve an execution accessible to the authenticated user."""
        request = GetExecutionRequest(execution_id=execution_id)
        actor = resolve_actor(ctx)

        try:
            execution = execution_service.get(
                actor,
                GetExecutionQuery(execution_id=request.execution_id),
            )
        except ExecutionNotFoundError as exc:
            raise ToolError("Execution not found or not accessible.") from exc

        return ExecutionDetails.model_validate(
            execution,
            from_attributes=True,
        )

    server.add_tool(
        list_agents,
        name="list_agents",
        description=(
            "List agents accessible to the authenticated user. "
            "An optional team filter can narrow the results."
        ),
        structured_output=True,
    )

    server.add_tool(
        get_agent,
        name="get_agent",
        description="Retrieve details of an authorized agent.",
        structured_output=True,
    )

    server.add_tool(
        invoke_agent,
        name="invoke_agent",
        description=(
            "Submit a task to an authorized agent version. "
            "Currently unavailable until task persistence is implemented."
        ),
    )

    server.add_tool(
        get_execution,
        name="get_execution",
        description="Retrieve the status and details of an accessible execution.",
        structured_output=True,
    )
