# Changelog

All notable changes are documented here.

## [1.1.0] - 2026-07-18

### Added

- Bounded `bts-miner repo-audit` command for public GitHub repositories.
- Static detection of miner and validator candidates, scoring, GPU, API, port,
  uptime, eligibility, dependency, Docker, and install-script signals.
- Sanitized JSON assessment-profile and Markdown report outputs.
- Hard archive, file-count, uncompressed-size, analysis-count, and per-file
  safety ceilings.
- Five timestamped no-GPU-path case studies that must be revalidated before
  use.

### Changed

- Agent contracts now permit bounded public metadata refreshes and static
  repository audits without approval.
- Agents must still stop for approval before executing code, installing
  dependencies, writing to GitHub, using credentials, deploying, registering,
  or spending.
- Repository audits feed a conservative `RESEARCH` profile into the existing
  assessment engine.

## [1.0.1] - 2026-07-18

### Added

- Installable `bts-miner` CLI with `doctor`, `demo`, `assess`, and `report`.
- Stable JSON envelopes and machine-readable input errors.
- Deterministic no-wallet, no-GPU local miner/validator demo.
- Evidence-gated decision engine and P10/P50/P90 PnL model.
- Sanitized JSON templates and fictional example profiles.
- Standard-library tests, local-link checks, and public-safety scanning.
- macOS/Linux GitHub Actions workflow.
- Beginner guides, repository audit, mainnet checklist, and optional-services
  guide.
- Native instruction files for Codex, Claude, and Cursor.
- Portable contracts for OpenClaw and TauNinja.
- Community issue, pull request, conduct, support, and security files.

### Changed

- Repositioned the project as Outsider Mining: Bittensor Agentic Starter Mode.
- Made research and simulation no-wallet by default.
- Replaced universal Axon, stake, whitelist, uptime, and restart assumptions
  with mechanism-specific gates.
- Removed the real-subnet netuid from public runtime templates.

### Removed

- Generic whitelist request helper.
- Duplicate YAML candidate profiles.
- Blind zero-reward restart defaults.

## [1.0.0]

- Initial evidence-gated subnet mining method.
