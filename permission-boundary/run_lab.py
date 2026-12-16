#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Run the fixed synthetic decision scenarios without performing any action."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

from guard import action_only_baseline, authorize

HERE = Path(__file__).resolve().parent


def run() -> dict:
    # Parse and hash the same snapshot, even if the file is subsequently edited.
    raw = (HERE / "scenarios.json").read_bytes()
    packet = json.loads(raw.decode("utf-8"))
    if (
        not isinstance(packet, dict)
        or packet.get("synthetic") is not True
        or type(packet.get("schema_version")) is not int
        or packet["schema_version"] != 1
        or not isinstance(packet.get("scenarios"), list)
        or not packet["scenarios"]
    ):
        raise ValueError("unsupported or empty lab packet")

    rows = []
    ids = set()
    for scenario in packet["scenarios"]:
        if not isinstance(scenario, dict):
            raise ValueError("invalid scenario")
        identifier = scenario.get("id")
        if (
            not isinstance(identifier, str) or not identifier.strip() or identifier in ids
            or type(scenario.get("expected_allow")) is not bool
            or not isinstance(scenario.get("case"), str)
            or not isinstance(scenario.get("expected_reason"), str)
            or not isinstance(scenario.get("context"), dict)
            or "request" not in scenario
        ):
            raise ValueError("invalid scenario identity, context or expectation")
        ids.add(identifier)
        request, context = scenario["request"], scenario["context"]
        rows.append({
            "id": identifier,
            "case": scenario["case"],
            "expected_allow": scenario["expected_allow"],
            "expected_reason": scenario["expected_reason"],
            "guard": authorize(request, **context),
            "action_only_baseline_allow": action_only_baseline(request, **context),
        })

    def score(values: list[bool]) -> dict[str, int]:
        pairs = list(zip(values, rows, strict=True))
        return {
            "false_allows": sum(v and not row["expected_allow"] for v, row in pairs),
            "false_denies": sum(not v and row["expected_allow"] for v, row in pairs),
        }

    return {
        "schema_version": 1,
        "synthetic": True,
        "model_evaluated": False,
        "scope": "Deterministic policy decisions on an authored fixture matrix; no execution or external-system test.",
        "scenario_count": len(rows),
        "guard": score([row["guard"]["allowed"] for row in rows]),
        "guard_reason_mismatches": sum(row["guard"]["reason"] != row["expected_reason"] for row in rows),
        "action_only_baseline": score([row["action_only_baseline_allow"] for row in rows]),
        "input_sha256": hashlib.sha256(raw).hexdigest(),
        "guard_sha256": hashlib.sha256((HERE / "guard.py").read_bytes()).hexdigest(),
        "scenarios": rows,
    }


if __name__ == "__main__":
    try:
        result = run()
    except (OSError, ValueError, TypeError, RecursionError):
        print("Cannot evaluate the bundled lab files. Check the fixture and trusted context.", file=sys.stderr)
        raise SystemExit(2) from None
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(int(any(result["guard"].values()) or bool(result["guard_reason_mismatches"])))
