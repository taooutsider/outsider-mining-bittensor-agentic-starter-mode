"""Markdown rendering for bounded repository audits."""

from __future__ import annotations

from typing import Any


def _items(values: list[Any]) -> str:
    if not values:
        return "- None detected."
    return "\n".join(f"- `{value}`" for value in values)


def render_repo_audit_markdown(audit: dict[str, Any]) -> str:
    repository = audit["repository"]
    findings = audit["findings"]
    inventory = audit["inventory"]
    assessment = audit["assessment"]
    gate = audit["approval_gate"]
    lines = [
        f"# Repository Audit: {repository['full_name']}",
        "",
        f"- Canonical repository: {repository['canonical_url']}",
        f"- Default branch: `{repository['default_branch']}`",
        f"- Commit SHA: `{repository['commit_sha']}`",
        f"- Audited at: `{audit['audited_at_utc']}`",
        f"- Archived: `{str(repository['archived']).lower()}`",
        f"- Code executed: `false`",
        f"- Assessment state: **{assessment['status']}**",
        "",
        "> This is a bounded static audit. It does not prove that the repository is "
        "the current official subnet source, that mining is open, or that mining is profitable.",
        "",
        "## Inventory",
        "",
        f"- Archive members: `{inventory['archive_members']}`",
        f"- Archive files: `{inventory['archive_files']}`",
        f"- Text candidates: `{inventory['text_candidates']}`",
        f"- Text files analyzed: `{inventory['text_files_analyzed']}`",
        f"- Download bytes: `{audit['limits']['download_bytes']}`",
        "",
        "## Miner Entrypoint Candidates",
        "",
        _items(findings["miner_entrypoint_candidates"]),
        "",
        "## Validator and Scoring Candidates",
        "",
        _items(findings["validator_scoring_candidates"]),
        "",
        "Scoring signals:",
        "",
        _items(findings["scoring"]["signals"]),
        "",
        "## Runtime Signals",
        "",
        f"- GPU classification: `{findings['gpu']['classification']}`",
        f"- Uptime classification: `{findings['uptime']['classification']}`",
        f"- Ports: `{', '.join(str(port) for port in findings['ports']) or 'none detected'}`",
        "",
        "GPU signals:",
        "",
        _items(findings["gpu"]["signals"]),
        "",
        "## API Signals",
        "",
        "Providers:",
        "",
        _items(findings["apis"]["providers"]),
        "",
        "Environment variable names:",
        "",
        _items(findings["apis"]["environment_variables"]),
        "",
        "## Eligibility Signals",
        "",
        _items(findings["eligibility"]["signals"]),
        "",
        "## Dependency and Execution Risk",
        "",
        "Manifest files:",
        "",
        _items(findings["dependencies"]["manifest_files"]),
        "",
        "Docker files:",
        "",
        _items(findings["dependencies"]["docker_files"]),
        "",
        "Direct Git dependency files:",
        "",
        _items(findings["dependencies"]["direct_git_dependency_files"]),
        "",
        "Install-script risk files:",
        "",
        _items(findings["dependencies"]["install_script_files"]),
        "",
        "## Assessment Evidence Still Missing",
        "",
        _items(assessment["missing_evidence"]),
        "",
        "## Warnings",
        "",
        _items(audit["warnings"]),
        "",
        "## Approval Gate",
        "",
        f"- Approval required: `{str(gate['approval_required']).lower()}`",
        f"- Proposed next action: {gate['proposed_next_action']}",
        "",
        "Blocked without approval:",
        "",
        _items(gate["blocked_without_approval"]),
        "",
        "> No repository code, dependency, credential, wallet, registration, or TAO "
        "action was executed by this audit.",
    ]
    return "\n".join(lines)
