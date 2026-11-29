"""Standalone PhantomLedger FinOps application built on NecroOps Skeleton Core."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from core.skeleton_engine import SkeletonEngine  # noqa: E402
from server import run_server  # noqa: E402


def create_finops_engine() -> SkeletonEngine:
    eng = SkeletonEngine(ROOT / "packs")
    eng.switch_pack("phantom-finops")
    return eng


if __name__ == "__main__":
    if "--demo" in sys.argv:
        eng = create_finops_engine()
        print(json.dumps(eng.evaluate({"vendor_domain": "phantom-drain.xyz", "amount_usd": 420.0, "hourly_burn_usd": 460.0}), indent=2))
    else:
        run_server(port=8411)
