"""Standalone SpecterOps SRE application built on NecroOps Skeleton Core."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from core.skeleton_engine import SkeletonEngine  # noqa: E402
from server import run_server  # noqa: E402


def create_sre_engine() -> SkeletonEngine:
    eng = SkeletonEngine(ROOT / "packs")
    eng.switch_pack("specterops-sre")
    return eng


if __name__ == "__main__":
    if "--demo" in sys.argv:
        eng = create_sre_engine()
        print(json.dumps(eng.evaluate({"service": "payment-worker", "error_rate_pct": 14.8, "p99_ms": 2400, "log_line": "OOMKilled"}), indent=2))
    else:
        run_server(port=8410)
