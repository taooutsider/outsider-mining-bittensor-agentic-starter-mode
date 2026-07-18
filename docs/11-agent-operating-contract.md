# Agent Operating Contract

Use this contract with Codex, Claude, Cursor, OpenClaw, TauNinja, or another
tool-capable coding agent.

## Required Behavior

The agent must:

1. Work in read-only mode until the evidence packet is complete.
2. Separate verified facts, inference, and unknowns.
3. Timestamp chain evidence.
4. Confirm the current official subnet identity and repository.
5. Read miner and validator code.
6. Identify every eligibility, hardware, API, uptime, and capital gate.
7. Prefer a free test before registration.
8. Measure recurring cost and P10/P50/P90 return.
9. Never request or expose a seed phrase.
10. Stop before registration, paid spend, deployment, publication, or wallet
    action.

## Ready-to-Use Prompt

```text
Evaluate this Bittensor subnet as a no-dedicated-GPU mining candidate.

Constraints:
- research and simulation first
- no wallet access
- no registration, transfer, stake, deploy, paid API call, or publication
- use current on-chain state and the current official repository
- inspect both miner and validator/scoring code
- distinguish subnet emission from miner-side allocation and individual reward
- identify GPU, CPU, RAM, disk, Docker, public IP, uptime, API, stake,
  whitelist, account-age, KYC, and platform gates
- find the closest free demo, testnet, benchmark, or replay
- produce a sanitized profile compatible with bts-miner assess
- return RESEARCH, GO-DEMO, WAIT, NO-GO, or GO-REGISTER
- treat GO-REGISTER as a human approval request, not authorization

Output:
1. evidence and freshness
2. work-to-score-to-reward path
3. technical fit
4. cost and P10/P50/P90 economics
5. blockers and confidence
6. next safe action
```

## Required Report

```text
Status:
Confidence:
Fresh evidence:
Official repository:
Miner work:
Validator scoring:
Eligibility:
Infrastructure:
Recurring cost:
P10/P50/P90:
Blockers:
Unknowns:
Next safe action:
```

## Prohibited Autonomy

Without explicit current approval, the agent must not:

- Create or import a wallet.
- Read keyfiles.
- Register a hotkey.
- Transfer, stake, swap, or spend TAO.
- Purchase API or cloud capacity.
- Deploy a public miner.
- Publish a repository, pull request, issue, or access request.
