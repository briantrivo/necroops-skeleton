# Design Document — NecroOps Skeleton

## Architecture Overview
```
┌─────────────────────────────────────────────────────────────────────────┐
│                     Kiro Spec + Steering + Hooks + MCP                  │
└───────────────────────────────┬─────────────────────────────────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        ▼                       ▼                       ▼
 [SpecterOps SRE]      [PhantomLedger FinOps]   [CryptWatch SecAudit]
  packs/specterops.json  packs/phantom.json      packs/cryptwatch.json
        └───────────────────────┼───────────────────────┘
                                ▼
             ┌──────────────────────────────────────┐
             │   core/skeleton_engine.py (Kernel)   │
             │  - Manifest Loader & Validator       │
             │  - Regex / Threshold / Field Engine  │
             │  - SHA-256 Cryptographic Audit Log   │
             └──────────┬───────────────┬───────────┘
                        ▼               ▼
              server.py (HTTP)   mcp/necroops_mcp.py (Stdio MCP)
                        │
                        ▼
         web/index.html & docs/index.html (Halloween UI)
```

## Design Principles
1. **Zero External Dependencies:** Pure Python 3.10+ stdlib for backend, test suite, and MCP server; pure HTML/CSS/JS for the interactive GitHub Pages sandbox.
2. **True Skeleton Polymorphism:** Zero `if pack == "sre"` branches in `core/skeleton_engine.py`. All domain behavior is driven purely by declarative JSON manifests (`packs/*.json`).
3. **Costume Contest Aesthetics:** Obsidian Midnight (`#07080f`), Spectral Mint (`#14f195`), Pumpkin Amber (`#ff7b00`), and Ghost Violet (`#9d4edd`) with crisp typography and live telemetry.
