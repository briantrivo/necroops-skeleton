# Workspace Structure Steering

- `.kiro/` — Committed to GitHub (specs, steering, agent hooks, MCP config). NEVER gitignore `.kiro/`.
- `core/` — Domain-agnostic skeleton kernel (`skeleton_engine.py`).
- `packs/` — Declarative JSON application manifests (`specterops.json`, `phantom.json`, `cryptwatch.json`).
- `mcp/` — Native stdio Model Context Protocol server (`necroops_mcp.py`).
- `web/` & `docs/` — Local dashboard and standalone GitHub Pages interactive sandbox.
- `tests/` — Automated unit, HTTP E2E, and MCP protocol tests.
- `demo/` — 1080p narrated walkthrough generator & rendered MP4.
