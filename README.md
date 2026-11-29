# NecroOps Skeleton — 3-in-1 Manifest-Driven Runtime Built with Kiro

**Built for Kiroween 2026 — Skeleton Crew Category**  
**Live Interactive Sandbox (GitHub Pages):** `https://briantrivo.github.io/necroops-skeleton/`

---

## Inspiration & Problem
Engineering teams build the same policy evaluation, risk scoring, audit logging, and MCP server plumbing over and over again for SRE incident triage, FinOps spend guardrails, and SecOps prompt-injection firewalls.

## What It Does (One Skeleton → Three Distinct Applications)
**NecroOps Skeleton** proves true skeleton polymorphism: **zero domain `if/else` branching** in `core/skeleton_engine.py`. Swapping a single declarative JSON manifest under `packs/` morphs the exact same kernel, HTTP control plane, Web UI, and stdio MCP server into three distinct production tools:

1. **`SpecterOps SRE`** (`packs/specterops.json`) — Detects 5xx error storms, P99 latency breaches, and fatal `OOMKilled` crashes with automatic rollback remediations.
2. **`PhantomLedger FinOps`** (`packs/phantom.json`) — Enforces per-transaction spend ceilings, approved vendor allowlists, and hourly burn-rate alerts for AI agents.
3. **`CryptWatch SecAudit`** (`packs/cryptwatch.json`) — Blocks LLM prompt injections, AWS/API key leaks (`AKIA...`, `sk-...`), and oversized payloads.

## How Kiro Was Used (`.kiro/` Committed at Repo Root)
- **Spec-Driven Development (`.kiro/specs/skeleton-core/`):** EARS-formatted `requirements.md`, architectural `design.md`, and tracked `tasks.md`.
- **Steering Docs (`.kiro/steering/`):** `product.md`, `tech.md`, and `structure.md` governing zero-dependency modularity.
- **Agent Hooks (`.kiro/hooks/`):** `auto-test-on-save.kiro.hook` and `manifest-lint.kiro.hook` to keep tests and manifests green on every edit.
- **Native MCP Integration (`.kiro/settings/mcp.json` + `mcp/necroops_mcp.py`):** Exposes `list_packs`, `evaluate_event`, and `get_audit_summary` over JSON-RPC 2.0 stdio.

## Quickstart (Zero External Dependencies — Python 3.10+)

```bash
# Run automated unit, HTTP E2E, and MCP stdio tests (7 tests)
python -m unittest discover -s tests -v

# Start local HTTP Control Plane & Dashboard
python server.py
# Open http://127.0.0.1:8409
```

## License
MIT © 2026 Brian Vo (`OhanaNeonSquad`)
