# Requirements Document — NecroOps Skeleton Core

## Introduction
**NecroOps Skeleton** is a lean, zero-dependency, manifest-driven multi-application skeleton built for **Kiroween 2026 (Skeleton Crew Category)**. From a single deterministic policy, telemetry, and MCP execution kernel, swapping one JSON pack manifest morphs the runtime into three distinct production-grade applications: **SpecterOps SRE**, **PhantomLedger FinOps**, and **CryptWatch SecAudit**.

## Requirements (EARS Format)

### Requirement 1: Deterministic Pack Manifest Loading
**User Story:** As a developer, I want to instantiate a new domain application by supplying a declarative JSON pack manifest, so that I never duplicate routing, scoring, or audit-ledger boilerplate.

#### Acceptance Criteria
1. WHEN the system starts or receives a pack-switch request (`POST /api/pack`), THE Skeleton Kernel SHALL load the target manifest (`specterops-sre`, `phantom-finops`, or `cryptwatch-sec`) and reconfigure active rules, severities, and sample probes without restarting the process.
2. IF an unknown `pack_id` is requested, THEN THE Skeleton Kernel SHALL return an explicit structured error (`HTTP 400`) and preserve the currently active pack.

### Requirement 2: Real-Time Rule Evaluation & Risk Scoring
**User Story:** As an operator, I want every incoming event payload evaluated deterministically against the active pack's rules, so that dangerous actions are blocked with auditable evidence.

#### Acceptance Criteria
1. WHEN an event payload is submitted to `POST /api/evaluate`, THE Rule Engine SHALL evaluate all enabled rules in the active pack manifest, compute a bounded risk score (`0–100`), and emit an `ALLOW`, `WARN`, or `BLOCK` verdict.
2. WHEN any rule with `action: "BLOCK"` matches, THE Rule Engine SHALL set the overall verdict to `BLOCK` regardless of lower-severity warnings.
3. WHEN an event is evaluated, THE Skeleton Kernel SHALL append an immutable entry with a SHA-256 audit digest to the in-memory ledger.

### Requirement 3: Live MCP (Model Context Protocol) Tooling
**User Story:** As an AI coding assistant inside Kiro, I want a zero-dependency stdio MCP server exposing `list_packs`, `evaluate_event`, and `get_audit_summary`, so that agents can invoke any skeleton application natively.

#### Acceptance Criteria
1. WHEN an MCP client sends JSON-RPC `initialize` or `tools/list` over stdio, THE NecroOps MCP Server SHALL respond with valid MCP 2024-11-05 JSON-RPC responses.
2. WHEN an MCP client calls `tools/call` for `evaluate_event`, THE NecroOps MCP Server SHALL execute the exact same `SkeletonEngine` used by the HTTP server and web dashboard.
