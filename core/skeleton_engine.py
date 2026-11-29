"""Domain-agnostic NecroOps Skeleton Kernel (zero external dependencies).

Drives multiple distinct applications purely from JSON pack manifests in `packs/`.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REQUIRED_PACK_KEYS = {"pack_id", "app_name", "tagline", "rules", "samples"}


@dataclass
class AuditEntry:
    id: str
    timestamp: float
    pack_id: str
    app_name: str
    verdict: str  # ALLOW | WARN | BLOCK
    risk_score: int
    matched_rules: list[dict[str, Any]]
    remediations: list[str]
    payload_preview: dict[str, Any]
    audit_digest: str


def load_packs_from_dir(packs_dir: Path) -> dict[str, dict[str, Any]]:
    packs: dict[str, dict[str, Any]] = {}
    for p in sorted(packs_dir.glob("*.json")):
        data = json.loads(p.read_text(encoding="utf-8"))
        missing = REQUIRED_PACK_KEYS - set(data.keys())
        if missing:
            raise ValueError(f"Pack {p.name} missing required keys: {sorted(missing)}")
        packs[str(data["pack_id"])] = data
    if not packs:
        raise RuntimeError(f"No valid pack manifests found in {packs_dir}")
    return packs


def _rule_matches(rule: dict[str, Any], payload: dict[str, Any]) -> bool:
    op = str(rule.get("op", ""))
    field = str(rule.get("field", ""))
    if field not in payload:
        return False
    val = payload[field]

    if op == "threshold_gt":
        return float(val) > float(rule["value"])
    if op == "threshold_lt":
        return float(val) < float(rule["value"])
    if op == "regex_any":
        text = str(val)
        return any(re.search(pat, text, re.IGNORECASE) for pat in rule.get("patterns", []))
    if op == "not_in_list":
        allowed = {str(x).lower() for x in rule.get("allowed", [])}
        return str(val).strip().lower() not in allowed
    raise ValueError(f"Unsupported rule operator: {op}")


class SkeletonEngine:
    def __init__(self, packs_dir: Path) -> None:
        self.packs_dir = packs_dir
        self.packs = load_packs_from_dir(packs_dir)
        self.active_pack_id = next(iter(self.packs.keys()))
        self.ledger: list[AuditEntry] = []

    def list_packs(self) -> list[dict[str, Any]]:
        return [
            {
                "pack_id": p["pack_id"],
                "app_name": p["app_name"],
                "tagline": p["tagline"],
                "badge": p.get("badge", ""),
                "accent": p.get("accent", "#14f195"),
                "rule_count": len(p["rules"]),
                "sample_count": len(p["samples"]),
            }
            for p in self.packs.values()
        ]

    def switch_pack(self, pack_id: str) -> dict[str, Any]:
        if pack_id not in self.packs:
            raise KeyError(f"Unknown pack_id: {pack_id}")
        self.active_pack_id = pack_id
        return self.packs[pack_id]

    def evaluate(self, payload: dict[str, Any], pack_id: str | None = None) -> dict[str, Any]:
        pid = pack_id or self.active_pack_id
        if pid not in self.packs:
            raise KeyError(f"Unknown pack_id: {pid}")
        pack = self.packs[pid]

        matched: list[dict[str, Any]] = []
        remediations: list[str] = []
        risk = 0
        has_block = False
        has_warn = False

        for rule in pack["rules"]:
            if _rule_matches(rule, payload):
                action = str(rule.get("action", "WARN")).upper()
                if action == "BLOCK":
                    has_block = True
                else:
                    has_warn = True
                risk += int(rule.get("weight", 25))
                matched.append({"id": rule["id"], "name": rule["name"], "action": action})
                if rule.get("remediation"):
                    remediations.append(str(rule["remediation"]))

        risk_score = min(100, risk)
        verdict = "BLOCK" if has_block else ("WARN" if has_warn else "ALLOW")
        now = time.time()
        digest_src = json.dumps(
            {"pack_id": pid, "verdict": verdict, "risk": risk_score, "payload": payload, "ts": now},
            sort_keys=True,
        ).encode("utf-8")
        digest = "necro_" + hashlib.sha256(digest_src).hexdigest()[:40]

        entry = AuditEntry(
            id=f"nx-{len(self.ledger) + 1:04d}",
            timestamp=now,
            pack_id=pid,
            app_name=pack["app_name"],
            verdict=verdict,
            risk_score=risk_score,
            matched_rules=matched,
            remediations=remediations,
            payload_preview=payload,
            audit_digest=digest,
        )
        self.ledger.insert(0, entry)
        return asdict(entry)

    def snapshot(self) -> dict[str, Any]:
        active = self.packs[self.active_pack_id]
        return {
            "active_pack": active,
            "packs": self.list_packs(),
            "stats": {
                "total_events": len(self.ledger),
                "allowed": sum(1 for e in self.ledger if e.verdict == "ALLOW"),
                "warned": sum(1 for e in self.ledger if e.verdict == "WARN"),
                "blocked": sum(1 for e in self.ledger if e.verdict == "BLOCK"),
            },
            "ledger": [asdict(e) for e in self.ledger[:40]],
        }

    def reset(self) -> None:
        self.ledger.clear()
