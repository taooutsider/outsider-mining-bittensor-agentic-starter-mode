"""Markdown reports for subnet assessment results."""

from __future__ import annotations

from typing import Any


def render_markdown(profile: dict[str, Any], assessment: dict[str, Any]) -> str:
    candidate = profile.get("candidate", {})
    pnl = assessment["pnl"]
    name = candidate.get("name") or "Unknown"
    netuid = candidate.get("netuid")
    netuid_label = netuid if netuid is not None else "unknown"
    lines = [
        f"# Subnet Assessment: {name}",
        "",
        f"- Netuid: `{netuid_label}`",
        f"- Decision: **{assessment['status']}**",
        f"- Confidence: `{assessment['confidence']}`",
        f"- Capital action allowed by this tool: `false`",
    ]
    if assessment.get("candidate_score") is not None:
        lines.append(f"- Configurable candidate score: `{assessment['candidate_score']}`")

    lines.extend(["", "## Reasons"])
    items = assessment["reasons"] or ["No positive conclusion recorded."]
    lines.extend(f"- {item}" for item in items)

    lines.extend(["", "## Blockers"])
    blockers = assessment["blockers"] or ["None recorded."]
    lines.extend(f"- {item}" for item in blockers)

    lines.extend(["", "## Evidence Gaps"])
    missing = assessment.get("missing_evidence") or []
    invalid = assessment.get("invalid_evidence") or []
    if missing:
        lines.extend(f"- Missing: {item}" for item in missing)
    if invalid:
        lines.extend(f"- Invalid: {item}" for item in invalid)
    if not missing and not invalid:
        lines.append("- None recorded.")

    lines.extend(["", "## Unit Economics", "", "| Scenario | Reward USD/day | Cost USD/day | Net USD/day | Break-even |", "|---|---:|---:|---:|---:|"])
    for name in ("p10", "p50", "p90"):
        row = pnl["scenarios"][name]
        break_even = (
            f"{row['break_even_days']} days"
            if row["break_even_days"] is not None
            else "never"
        )
        lines.append(
            f"| {name.upper()} | {row['daily_reward_usd']:.4f} | "
            f"{row['daily_recurring_cost_usd'] + row['daily_amortized_burn_usd']:.4f} | "
            f"{row['daily_net_usd']:.4f} | {break_even} |"
        )

    lines.extend(["", "## Warnings"])
    warnings = assessment["warnings"] or ["None recorded."]
    lines.extend(f"- {item}" for item in warnings)

    lines.extend(
        [
            "",
            "## Next Action",
            "",
            assessment["next_action"],
            "",
            "> This report is an evidence checklist, not a profitability guarantee or transaction authorization.",
        ]
    )
    return "\n".join(lines)
