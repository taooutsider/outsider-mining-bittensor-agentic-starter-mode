"""Deterministic local miner-to-validator demonstration."""

from __future__ import annotations

import hashlib
import json
import time
from typing import Any


_CANDIDATES = [
    {
        "candidate": "alpha",
        "emission_active": True,
        "dedicated_gpu_required": False,
        "daily_reward_usd": 4.20,
        "daily_cost_usd": 1.10,
    },
    {
        "candidate": "beta",
        "emission_active": True,
        "dedicated_gpu_required": True,
        "daily_reward_usd": 9.00,
        "daily_cost_usd": 7.50,
    },
    {
        "candidate": "gamma",
        "emission_active": False,
        "dedicated_gpu_required": False,
        "daily_reward_usd": 3.00,
        "daily_cost_usd": 0.40,
    },
    {
        "candidate": "delta",
        "emission_active": True,
        "dedicated_gpu_required": False,
        "daily_reward_usd": 2.00,
        "daily_cost_usd": 2.30,
    },
]


def _solve_task(candidates: list[dict[str, Any]]) -> list[dict[str, Any]]:
    eligible = []
    for candidate in candidates:
        margin = candidate["daily_reward_usd"] - candidate["daily_cost_usd"]
        if (
            candidate["emission_active"]
            and not candidate["dedicated_gpu_required"]
            and margin > 0
        ):
            eligible.append(
                {
                    "candidate": candidate["candidate"],
                    "estimated_daily_margin_usd": round(margin, 2),
                }
            )
    return sorted(
        eligible,
        key=lambda row: (-row["estimated_daily_margin_usd"], row["candidate"]),
    )


def run_demo(variant: str = "valid") -> dict[str, Any]:
    """Run one offline task through a simulated validator."""

    started = time.perf_counter()
    expected = _solve_task(_CANDIDATES)
    response = _solve_task(_CANDIDATES)
    if variant == "invalid":
        response = [{"candidate": "beta", "estimated_daily_margin_usd": 1.50}]

    schema_valid = all(
        set(row) == {"candidate", "estimated_daily_margin_usd"}
        and isinstance(row["candidate"], str)
        and isinstance(row["estimated_daily_margin_usd"], (int, float))
        for row in response
    )
    accepted = schema_valid and response == expected
    score = 1.0 if accepted else 0.0
    elapsed_ms = round((time.perf_counter() - started) * 1000, 3)
    payload = json.dumps(_CANDIDATES, sort_keys=True, separators=(",", ":"))

    return {
        "demo_status": "PASS" if accepted else "FAIL",
        "challenge": {
            "id": "local-no-gpu-001",
            "input_sha256": hashlib.sha256(payload.encode("utf-8")).hexdigest(),
            "instruction": (
                "Select active, no-dedicated-GPU candidates with positive "
                "daily margin and sort best margin first."
            ),
            "candidate_count": len(_CANDIDATES),
        },
        "miner": {
            "mode": "offline_reference_agent",
            "response": response,
            "elapsed_ms": elapsed_ms,
        },
        "validator": {
            "schema_valid": schema_valid,
            "accepted": accepted,
            "score": score,
            "expected": expected,
        },
        "economics": {
            "wallet_used": False,
            "api_cost_usd": 0.0,
            "infrastructure_cost_usd": 0.0,
            "on_chain_reward_tao": 0.0,
            "reward_note": "Local simulation only; no on-chain reward is claimed.",
        },
        "flow_proven": [
            "task_received",
            "response_generated",
            "schema_validated",
            "score_assigned",
        ],
        "flow_not_proven": [
            "subnet_eligibility",
            "mainnet_validator_acceptance",
            "incentive",
            "emission",
            "profitability",
        ],
        "next_action": (
            "Assess a real candidate with fresh evidence"
            if accepted
            else "Fix the first rejected response before assessing a candidate"
        ),
    }
