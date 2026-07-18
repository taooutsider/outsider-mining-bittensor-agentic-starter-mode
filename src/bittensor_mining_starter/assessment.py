"""Evidence-gated subnet assessment and unit economics."""

from __future__ import annotations

from copy import deepcopy
import json
import re
from typing import Any


DECISION_STATES = {
    "RESEARCH",
    "GO-DEMO",
    "WAIT",
    "NO-GO",
    "GO-REGISTER",
    "LIVE-UNPROVEN",
    "LIVE-PROVEN",
}

_REQUIRED_PATHS = (
    "candidate.netuid",
    "candidate.name",
    "candidate.official_repository",
    "candidate.evidence_fresh",
    "chain.emission_active",
    "chain.miner_allocation_active",
    "chain.active_validators",
    "chain.active_miners",
    "chain.positive_incentive_miners",
    "chain.registration_open",
    "chain.registration_burn_tao",
    "mechanism.validator_code_reviewed",
    "mechanism.scoring_path_verified",
    "mechanism.dedicated_gpu_required",
    "mechanism.public_endpoint_required",
    "mechanism.continuous_uptime_required",
    "mechanism.paid_api_required",
    "simulation.available",
    "simulation.passed",
    "economics.tao_price_usd",
    "economics.daily_reward_tao.p10",
    "economics.daily_reward_tao.p50",
    "economics.daily_reward_tao.p90",
    "economics.daily_api_cost_usd",
    "economics.daily_infra_cost_usd",
    "economics.daily_compute_cost_usd",
    "economics.amortization_days",
    "operator.dedicated_gpu_available",
    "operator.public_endpoint_available",
    "operator.continuous_uptime_available",
    "operator.max_daily_api_cost_usd",
    "operator.max_daily_infra_cost_usd",
    "operator.max_registration_burn_tao",
    "operator.max_break_even_days",
    "security.coldkey_on_miner_host",
    "security.human_approval_required",
    "security.secrets_in_profile",
)

_BOOLEAN_PATHS = (
    "candidate.evidence_fresh",
    "chain.emission_active",
    "chain.miner_allocation_active",
    "chain.registration_open",
    "mechanism.validator_code_reviewed",
    "mechanism.scoring_path_verified",
    "mechanism.dedicated_gpu_required",
    "mechanism.public_endpoint_required",
    "mechanism.continuous_uptime_required",
    "mechanism.paid_api_required",
    "simulation.available",
    "simulation.passed",
    "operator.dedicated_gpu_available",
    "operator.public_endpoint_available",
    "operator.continuous_uptime_available",
    "security.coldkey_on_miner_host",
    "security.human_approval_required",
    "security.secrets_in_profile",
)

_NONNEGATIVE_NUMBER_PATHS = (
    "chain.registration_burn_tao",
    "economics.tao_price_usd",
    "economics.daily_reward_tao.p10",
    "economics.daily_reward_tao.p50",
    "economics.daily_reward_tao.p90",
    "economics.daily_api_cost_usd",
    "economics.daily_infra_cost_usd",
    "economics.daily_compute_cost_usd",
    "operator.max_daily_api_cost_usd",
    "operator.max_daily_infra_cost_usd",
    "operator.max_registration_burn_tao",
    "operator.max_break_even_days",
)

_NONNEGATIVE_INTEGER_PATHS = (
    "chain.active_validators",
    "chain.active_miners",
    "chain.positive_incentive_miners",
)

_FORBIDDEN_PROFILE_KEYS = {
    "api_key",
    "access_token",
    "coldkey",
    "hotkey",
    "mnemonic",
    "private_key",
    "secret_phrase",
    "seed_phrase",
    "ss58",
    "wallet",
    "wallet_address",
}

_SECRET_VALUE_PATTERNS = {
    "api_credential_shape": re.compile(
        r"\b(?:sk-or-v1-|fc-[A-Za-z0-9]{16,}|cpk_[A-Za-z0-9._-]{16,})"
    ),
    "ss58_address_shape": re.compile(r"\b5[1-9A-HJ-NP-Za-km-z]{46,48}\b"),
    "private_key_block": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
}


def _get(data: dict[str, Any], path: str) -> Any:
    value: Any = data
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            return None
        value = value[part]
    return value


def _number(value: Any, default: float = 0.0) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return default
    return float(value)


def _missing_paths(profile: dict[str, Any]) -> list[str]:
    return [path for path in _REQUIRED_PATHS if _get(profile, path) is None]


def _is_number(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float))


def _invalid_paths(profile: dict[str, Any]) -> list[str]:
    invalid: list[str] = []

    netuid = _get(profile, "candidate.netuid")
    if netuid is not None and (
        isinstance(netuid, bool) or not isinstance(netuid, int) or netuid <= 0
    ):
        invalid.append("candidate.netuid must be a positive integer")

    for path in ("candidate.name", "candidate.official_repository"):
        value = _get(profile, path)
        if value is not None and (not isinstance(value, str) or not value.strip()):
            invalid.append(f"{path} must be a non-empty string")

    repository = _get(profile, "candidate.official_repository")
    if isinstance(repository, str) and not repository.startswith("https://"):
        invalid.append("candidate.official_repository must use https://")

    example_only = _get(profile, "candidate.example_only")
    if example_only is not None and not isinstance(example_only, bool):
        invalid.append("candidate.example_only must be boolean")

    for path in _BOOLEAN_PATHS:
        value = _get(profile, path)
        if value is not None and not isinstance(value, bool):
            invalid.append(f"{path} must be boolean")

    for path in _NONNEGATIVE_NUMBER_PATHS:
        value = _get(profile, path)
        if value is not None and (not _is_number(value) or value < 0):
            invalid.append(f"{path} must be a non-negative number")

    for path in _NONNEGATIVE_INTEGER_PATHS:
        value = _get(profile, path)
        if value is not None and (
            isinstance(value, bool) or not isinstance(value, int) or value < 0
        ):
            invalid.append(f"{path} must be a non-negative integer")

    amortization = _get(profile, "economics.amortization_days")
    if amortization is not None and (not _is_number(amortization) or amortization <= 0):
        invalid.append("economics.amortization_days must be greater than zero")

    for path in ("mechanism.temporary_blockers", "mechanism.structural_blockers"):
        value = _get(profile, path)
        if value is not None and (
            not isinstance(value, list)
            or any(not isinstance(item, str) or not item.strip() for item in value)
        ):
            invalid.append(f"{path} must be a list of non-empty strings")

    rewards = [
        _get(profile, f"economics.daily_reward_tao.{name}")
        for name in ("p10", "p50", "p90")
    ]
    if all(_is_number(value) for value in rewards) and not (
        rewards[0] <= rewards[1] <= rewards[2]
    ):
        invalid.append("daily reward scenarios must satisfy p10 <= p50 <= p90")

    scores = profile.get("scores")
    if scores is not None:
        if not isinstance(scores, dict):
            invalid.append("scores must be an object")
        else:
            for key in (
                "reward_potential",
                "recurring_cost",
                "setup_effort",
                "operational_risk",
                "infrastructure_fit",
            ):
                value = scores.get(key)
                if not _is_number(value) or not 0 <= value <= 10:
                    invalid.append(f"scores.{key} must be between 0 and 10")

    runtime = profile.get("runtime")
    if runtime is not None:
        if not isinstance(runtime, dict):
            invalid.append("runtime must be an object")
        else:
            for key, value in runtime.items():
                if key in {
                    "registered",
                    "valid_work_observed",
                    "positive_score_observed",
                    "positive_incentive_observed",
                    "positive_reward_observed",
                } and not isinstance(value, bool):
                    invalid.append(f"runtime.{key} must be boolean")

    return invalid


def _secret_risks(profile: dict[str, Any]) -> list[str]:
    risks: list[str] = []

    def visit(value: Any, path: str = "") -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                child = f"{path}.{key}" if path else key
                if key.lower() in _FORBIDDEN_PROFILE_KEYS:
                    risks.append(f"forbidden field: {child}")
                visit(item, child)
        elif isinstance(value, list):
            for index, item in enumerate(value):
                visit(item, f"{path}[{index}]")

    visit(profile)
    serialized = json.dumps(profile, sort_keys=True)
    for name, pattern in _SECRET_VALUE_PATTERNS.items():
        if pattern.search(serialized):
            risks.append(name)
    return sorted(set(risks))


def calculate_pnl(profile: dict[str, Any]) -> dict[str, Any]:
    economics = profile.get("economics", {})
    chain = profile.get("chain", {})
    tao_price = _number(economics.get("tao_price_usd"))
    burn_tao = _number(chain.get("registration_burn_tao"))
    daily_cost = sum(
        _number(economics.get(key))
        for key in (
            "daily_api_cost_usd",
            "daily_infra_cost_usd",
            "daily_compute_cost_usd",
        )
    )
    amortization_days = max(_number(economics.get("amortization_days"), 1.0), 1.0)
    burn_usd = burn_tao * tao_price
    amortized_burn = burn_usd / amortization_days
    scenarios: dict[str, Any] = {}

    rewards = economics.get("daily_reward_tao", {})
    for name in ("p10", "p50", "p90"):
        reward_tao = _number(rewards.get(name))
        reward_usd = reward_tao * tao_price
        operating_net = reward_usd - daily_cost
        net_after_burn = operating_net - amortized_burn
        break_even = burn_usd / operating_net if operating_net > 0 else None
        scenarios[name] = {
            "daily_reward_tao": round(reward_tao, 8),
            "daily_reward_usd": round(reward_usd, 4),
            "daily_recurring_cost_usd": round(daily_cost, 4),
            "daily_amortized_burn_usd": round(amortized_burn, 4),
            "daily_net_usd": round(net_after_burn, 4),
            "break_even_days": round(break_even, 2) if break_even is not None else None,
        }

    return {
        "tao_price_usd": round(tao_price, 4),
        "registration_burn_tao": round(burn_tao, 8),
        "registration_burn_usd": round(burn_usd, 4),
        "amortization_days": round(amortization_days, 2),
        "scenarios": scenarios,
    }


def _candidate_score(profile: dict[str, Any]) -> float | None:
    scores = profile.get("scores")
    if not isinstance(scores, dict):
        return None
    required = (
        "reward_potential",
        "recurring_cost",
        "setup_effort",
        "operational_risk",
        "infrastructure_fit",
    )
    if any(
        not _is_number(scores.get(key)) or not 0 <= scores[key] <= 10
        for key in required
    ):
        return None
    value = (
        0.35 * float(scores["reward_potential"])
        - 0.25 * float(scores["recurring_cost"])
        - 0.15 * float(scores["setup_effort"])
        - 0.15 * float(scores["operational_risk"])
        + 0.10 * float(scores["infrastructure_fit"])
    )
    return round(value, 3)


def evaluate_profile(profile: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one sanitized evidence profile without chain writes."""

    profile = deepcopy(profile)
    missing = _missing_paths(profile)
    invalid = _invalid_paths(profile)
    secret_risks = _secret_risks(profile)
    pnl = calculate_pnl(profile)
    reasons: list[str] = []
    warnings: list[str] = []
    blockers: list[str] = []
    decision = "RESEARCH"
    confidence = "low"

    if profile.get("schema_version") != 1:
        missing.append("schema_version=1")

    if secret_risks:
        blockers.append("The profile contains forbidden wallet or credential material.")
        return {
            "status": "NO-GO",
            "confidence": "high",
            "candidate_score": None,
            "reasons": reasons,
            "blockers": blockers,
            "warnings": warnings,
            "missing_evidence": sorted(set(missing)),
            "invalid_evidence": secret_risks,
            "pnl": pnl,
            "capital_action_allowed": False,
            "next_action": "Remove the private material and rotate it if it was exposed.",
        }

    if missing or invalid:
        reasons.append("The evidence packet is incomplete or invalid.")
        return {
            "status": decision,
            "confidence": confidence,
            "candidate_score": _candidate_score(profile),
            "reasons": reasons,
            "blockers": blockers,
            "warnings": warnings,
            "missing_evidence": sorted(set(missing)),
            "invalid_evidence": sorted(set(invalid)),
            "pnl": pnl,
            "capital_action_allowed": False,
            "next_action": "Complete the missing evidence with fresh read-only sources.",
        }

    candidate = profile["candidate"]
    chain = profile["chain"]
    mechanism = profile["mechanism"]
    simulation = profile["simulation"]
    operator = profile["operator"]
    security = profile["security"]
    runtime = profile.get("runtime", {})
    temporary = list(mechanism.get("temporary_blockers") or [])
    structural = list(mechanism.get("structural_blockers") or [])

    if security["secrets_in_profile"]:
        blockers.append("The profile contains secret material.")
        decision = "NO-GO"
        confidence = "high"
    elif security["coldkey_on_miner_host"]:
        blockers.append("Coldkey material must not be present on the miner host.")
        decision = "NO-GO"
        confidence = "high"
    elif not security["human_approval_required"]:
        blockers.append("Capital actions must retain an explicit human approval gate.")
        decision = "NO-GO"
        confidence = "high"
    elif structural:
        blockers.extend(str(item) for item in structural)
        decision = "NO-GO"
        confidence = "high"
    elif not candidate["evidence_fresh"]:
        blockers.append("Chain and repository evidence is stale.")
        decision = "RESEARCH"
        confidence = "low"
    elif not chain["emission_active"]:
        blockers.append("Subnet emission is inactive.")
        decision = "WAIT"
        confidence = "high"
    elif not chain["miner_allocation_active"]:
        blockers.append("No active miner-side allocation is proven.")
        decision = "WAIT"
        confidence = "high"
    elif chain["active_validators"] < 1 or not mechanism["scoring_path_verified"]:
        blockers.append("No functioning validator scoring path is proven.")
        decision = "WAIT"
        confidence = "high"
    elif not mechanism["validator_code_reviewed"]:
        blockers.append("Validator scoring code has not been reviewed.")
        decision = "RESEARCH"
        confidence = "low"
    elif chain["active_miners"] <= 1 or chain["positive_incentive_miners"] < 1:
        blockers.append("Competitive miner participation or positive incentive is unproven.")
        decision = "WAIT"
        confidence = "medium"
    elif not chain["registration_open"]:
        blockers.append("Registration is currently unavailable.")
        decision = "WAIT"
        confidence = "high"
    elif temporary:
        blockers.extend(str(item) for item in temporary)
        decision = "WAIT"
        confidence = "high"
    elif mechanism["dedicated_gpu_required"] and not operator["dedicated_gpu_available"]:
        blockers.append("The mechanism requires a dedicated GPU.")
        decision = "NO-GO"
        confidence = "high"
    elif mechanism["public_endpoint_required"] and not operator["public_endpoint_available"]:
        blockers.append("The mechanism requires a public endpoint.")
        decision = "NO-GO"
        confidence = "high"
    elif (
        mechanism["continuous_uptime_required"]
        and not operator["continuous_uptime_available"]
    ):
        blockers.append("The mechanism requires continuous uptime.")
        decision = "NO-GO"
        confidence = "high"
    elif (
        mechanism["paid_api_required"]
        and profile["economics"]["daily_api_cost_usd"]
        > operator["max_daily_api_cost_usd"]
    ):
        blockers.append("Expected API cost exceeds the operator limit.")
        decision = "NO-GO"
        confidence = "high"
    elif (
        profile["economics"]["daily_infra_cost_usd"]
        > operator["max_daily_infra_cost_usd"]
    ):
        blockers.append("Expected infrastructure cost exceeds the operator limit.")
        decision = "NO-GO"
        confidence = "high"
    elif chain["registration_burn_tao"] > operator["max_registration_burn_tao"]:
        blockers.append("Current registration burn exceeds the operator limit.")
        decision = "NO-GO"
        confidence = "high"
    elif not simulation["available"] or not simulation["passed"]:
        reasons.append("A relevant free simulation still needs to pass.")
        decision = "GO-DEMO"
        confidence = "medium"
    else:
        p50 = pnl["scenarios"]["p50"]
        if p50["daily_net_usd"] <= 0:
            blockers.append("P50 net PnL is not positive after recurring costs and burn.")
            decision = "NO-GO"
            confidence = "high"
        elif (
            p50["break_even_days"] is None
            or p50["break_even_days"] > operator["max_break_even_days"]
        ):
            blockers.append("P50 break-even exceeds the operator limit.")
            decision = "NO-GO"
            confidence = "high"
        elif runtime.get("registered") is True:
            proven = all(
                runtime.get(key) is True
                for key in (
                    "valid_work_observed",
                    "positive_score_observed",
                    "positive_incentive_observed",
                    "positive_reward_observed",
                )
            )
            decision = "LIVE-PROVEN" if proven else "LIVE-UNPROVEN"
            confidence = "high" if proven else "medium"
            reasons.append(
                "The runtime reward chain is proven."
                if proven
                else "Registration or process state exists, but the reward chain is incomplete."
            )
        else:
            decision = "GO-REGISTER"
            confidence = "high"
            reasons.append(
                "Technical, economic, eligibility, and security evidence passed."
            )

    if candidate.get("example_only") is True:
        if decision in {"GO-REGISTER", "LIVE-UNPROVEN", "LIVE-PROVEN"}:
            decision = "GO-DEMO"
            confidence = "high"
            reasons.append(
                "This fictional example cannot authorize registration or live status."
            )
        else:
            warnings.append("This is a fictional example for learning only.")

    if pnl["scenarios"]["p10"]["daily_net_usd"] < 0:
        warnings.append("P10 net PnL is negative; downside protection is required.")
    if mechanism["paid_api_required"]:
        warnings.append("API unit cost and rejected-task cost must be monitored.")

    next_actions = {
        "RESEARCH": "Complete or refresh the evidence packet.",
        "GO-DEMO": "Run the closest official free demo, testnet, or local replay.",
        "WAIT": "Recheck the temporary blocker at a defined time.",
        "NO-GO": "Do not spend; change the constraint or choose another subnet.",
        "GO-REGISTER": "Request explicit human approval for one safe registration.",
        "LIVE-UNPROVEN": "Diagnose the first missing reward-chain link before scaling.",
        "LIVE-PROVEN": "Optimize score while measuring net PnL.",
    }

    return {
        "status": decision,
        "confidence": confidence,
        "candidate_score": _candidate_score(profile),
        "reasons": reasons,
        "blockers": blockers,
        "warnings": warnings,
        "missing_evidence": [],
        "invalid_evidence": [],
        "pnl": pnl,
        "capital_action_allowed": False,
        "next_action": next_actions[decision],
    }
