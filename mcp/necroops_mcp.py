"""Zero-dependency stdio MCP Server (JSON-RPC 2.0) for NecroOps Skeleton."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.skeleton_engine import SkeletonEngine  # noqa: E402

TOOLS = [
    {
        "name": "list_packs",
        "description": "List all available NecroOps Skeleton application packs.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
    {
        "name": "evaluate_event",
        "description": "Evaluate an event payload against a chosen Skeleton pack manifest.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "pack_id": {"type": "string"},
                "payload": {"type": "object"},
            },
            "required": ["pack_id", "payload"],
        },
    },
    {
        "name": "get_audit_summary",
        "description": "Return current audit ledger statistics across evaluated events.",
        "inputSchema": {"type": "object", "properties": {}, "required": []},
    },
]


def handle_rpc(msg: dict[str, Any], engine: SkeletonEngine) -> dict[str, Any] | None:
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "necroops-skeleton-mcp", "version": "1.0.0"},
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "list_packs":
            out = engine.list_packs()
        elif name == "evaluate_event":
            out = engine.evaluate(dict(args.get("payload") or {}), pack_id=str(args["pack_id"]))
        elif name == "get_audit_summary":
            out = engine.snapshot()["stats"]
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {name}"},
            }
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(out, indent=2)}]},
        }
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method: {method}"}}


def main() -> None:
    engine = SkeletonEngine(ROOT / "packs")
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_rpc(json.loads(line), engine)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
