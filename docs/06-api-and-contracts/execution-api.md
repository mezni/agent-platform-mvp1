# Execution API

**Version:** 0.1.0  
**Status:** MVP1 implementation

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/executions` | Submit an execution |
| GET | `/api/v1/executions/{execution_id}` | Retrieve an execution |
| GET | `/api/v1/executions` | List executions |

## Development identity

The local development API accepts the `X-Demo-Subject` header.

Configured examples:

- `local|alice`
- `local|bob`
- `local|charlie`
- `local|diana`

The local identity provider resolves users and team permissions from the
insurance-demo YAML configuration.

This header is not authentication. It is disabled outside the development
environment. Production deployments must use a trusted OIDC authentication
adapter.

## Execution submission

Example:

    curl -X POST http://localhost:8000/api/v1/executions \
      -H "Content-Type: application/json" \
      -H "X-Demo-Subject: local|alice" \
      -d '{
        "agent_id": "<agent-uuid>",
        "agent_version_id": "<agent-version-uuid>"
      }'

A successful request returns HTTP 202 and an execution with status `queued`.

The execution is recorded but not processed in MVP1-06. Runtime processing
is introduced in MVP1-07.

## Authorization

- `execution:create` is required to submit an execution.
- `execution:read` is required to retrieve or list executions.
- Access is scoped to the actor's tenant and team memberships.
- Inaccessible resources are returned as HTTP 404.
- The API does not accept tenant, team, requester or status fields from
  the execution request.

## Current limitations

- Execution storage is currently in-memory.
- Executions are not yet dispatched to a worker.
- No sandbox or AI execution engine is started.
- PostgreSQL persistence and runtime processing are addressed in subsequent
  implementation increments.
