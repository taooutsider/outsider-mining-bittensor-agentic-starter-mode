# Claude Adapter

Claude should read the repository root `CLAUDE.md` before working.

## Start

```bash
bts-miner doctor
bts-miner demo
```

## Task Contract

```text
Investigate one Bittensor subnet without using a wallet. Verify fresh chain
state and the current official repository. Read the miner entrypoint and
validator scoring implementation. Separate facts, inferences, and unknowns.
Create a sanitized JSON evidence profile, then run bts-miner assess and report.
Do not spend, register, deploy, publish, or request seed material.
```

## Required Output

- Evidence and freshness.
- Work-to-score-to-reward path.
- Eligibility and infrastructure.
- Free-test result.
- P10/P50/P90 economics.
- Decision and confidence.
- First blocker and next safe action.

`GO-REGISTER` is a request for human review, not authorization.
