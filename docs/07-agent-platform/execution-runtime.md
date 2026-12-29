# Execution Runtime

| Field | Value |
|---|---|
| Document ID | AP-AGENT-002 |
| Version | 1.0.0 |
| Status | Draft |
| Owner | Runtime Engineering |
| Last updated | 2026-12-28 |

## 1. Purpose

The Execution Runtime is the platform component responsible for managing the lifecycle and resources of an agent execution. It is distinct from the AI Execution Engine, which adapts a specific SDK or framework to run the agent logic.

## 2. Responsibilities

- Accept a durable execution request from the worker/Execution Manager.
- Resolve and validate immutable agent package version.
- Establish execution context and correlation identifiers.
- Provision and destroy the per-execution sandbox.
- Configure resource, timeout, filesystem, and egress limits.
- Start and supervise the AI Execution Engine adapter.
- Provide authorized tool-call routing.
- Track status, heartbeat, cancellation, timeout, and retry.
- Collect structured results and candidate artifacts.
- Persist lifecycle events and cost/usage observations.
- Revoke temporary credentials and clean up resources.

## 3. Explicit non-responsibilities

The runtime does not:
- decide user identity based solely on agent input;
- grant permissions because an agent requests them;
- store long-term business truth in an SDK session;
- own the authoritative agent catalog;
- publish artifacts without an Artifact Publisher authorization decision;
- expose platform secrets to the sandbox.

## 4. Runtime and engine separation

**Execution Runtime:** manages process/container lifecycle, state, isolation, resources, cancellation, recovery, and cleanup.

**AI Execution Engine:** invokes the selected SDK/framework, supplies approved instructions and context, receives model/tool events, and returns structured outputs.

Define an `ExecutionEngine` interface so the Copilot SDK can be replaced or supplemented without rewriting the runtime. Validate the Copilot SDK's supported authentication and hosting model before pilot commitment.

## 5. Sandbox baseline

Each execution receives a fresh isolated sandbox. Baseline controls:
- non-root execution where possible;
- read-only base image and bounded writable workspace;
- CPU, memory, process, disk, and wall-clock limits;
- restricted outbound network with explicit allowlists;
- no Docker socket or host filesystem mount;
- no privileged mode;
- short-lived scoped credentials only when required;
- secret redaction and no credential persistence;
- cleanup on every terminal path.

A local Docker sandbox is suitable for development and demo validation but must not be assumed to provide the same isolation guarantees as a hardened production sandbox service.

## 6. Reliability

The runtime must support:
- idempotent start requests;
- durable state transitions;
- worker lease/heartbeat;
- cancellation propagation;
- bounded retry and recovery;
- timeout enforcement;
- orphaned sandbox detection;
- cleanup retries and operational alerts.

Queue delivery is assumed at-least-once. Runtime handlers must tolerate duplicate messages.

## 7. Observability

Propagate trace context across API, queue, worker, runtime, engine, sandbox instrumentation, and connectors. Record execution lifecycle events, tool-call metadata, policy decisions, and resource usage. Avoid capturing full prompts or sensitive payloads by default; enable content capture only after masking, access, and retention controls are validated.

## 8. MVP 1 boundary

MVP 1 implements one local execution worker, one supported engine adapter, Docker-based sandboxing, durable execution status, basic cancellation/timeout, tool-call trace, artifact collection, and deterministic cleanup. Advanced scheduling, autoscaling, multi-engine routing, and complex orchestration are later increments.
