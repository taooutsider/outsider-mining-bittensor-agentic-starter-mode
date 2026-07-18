# Monitoring and Incident Response

## Match the Mechanism Cadence

- Request mechanism: inspect every request and response.
- Block mechanism: inspect every meaningful scoring block.
- Epoch/tempo mechanism: inspect each completed window.
- Challenge mechanism: inspect submission, close, evaluation, and result times.
- Contribution mechanism: inspect accepted and scored contributions.

Polling every block does not improve a challenge that scores once per day.

## Minimum Metrics

- Registered status and UID, when live.
- Miner process or submission status.
- Requests/tasks received.
- Valid responses.
- Validator acceptance.
- Score.
- Incentive.
- Reward/emission.
- API, compute, and infrastructure cost.
- Net PnL.

## Zero-Reward Diagnosis

```text
registered
-> reachable or submitted
-> work received
-> output valid
-> validator accepted
-> score positive
-> incentive positive
-> reward positive
-> net PnL positive
```

Fix the first failed link. A blind restart cannot fix a closed challenge,
eligibility gate, wrong scoring logic, depleted API balance, or zero miner
allocation.

## Incident Severity

| Severity | Example | Safe response |
|---|---|---|
| Critical | Key exposure, unexpected transaction, malicious dependency | Stop runtime and isolate host; follow wallet incident plan |
| High | Deregistration, invalid outputs, API spend without accepted work | Stop paid calls; preserve evidence; diagnose |
| Medium | Latency regression, intermittent validator requests | Measure and correct first failed link |
| Information | Repository release, emission split, challenge schedule | Re-audit before changing runtime |

Do not rotate wallets, spend, or publish incident details automatically.
