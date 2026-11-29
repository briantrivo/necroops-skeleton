# Technical Steering — NecroOps Skeleton

- **Runtime:** Python 3.10+ standard library only (`http.server`, `json`, `re`, `hashlib`, `dataclasses`, `unittest`).
- **Frontend:** Vanilla HTML5/CSS3/ES2022 with zero build step so `docs/index.html` runs identically on GitHub Pages and `server.py`.
- **Rule Engine:** Supports `threshold_gt`, `threshold_lt`, `regex_any`, and `not_in_list` evaluators uniformly without domain-specific conditionals.
- **MCP Protocol:** JSON-RPC 2.0 over stdin/stdout (`initialize`, `tools/list`, `tools/call`).
