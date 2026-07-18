# Mainnet Readiness Checklist

Mainnet registration is allowed for consideration only when every applicable
item is checked.

## Identity and Chain

- [ ] Current subnet identity verified.
- [ ] Evidence timestamp or block recorded.
- [ ] Subnet emission active.
- [ ] Miner-side allocation active.
- [ ] Validator/scoring mechanism active.
- [ ] More than one active miner.
- [ ] Positive miner incentive observed.
- [ ] Registration currently available.
- [ ] Current burn recorded.

## Mechanism

- [ ] Official miner repository and commit recorded.
- [ ] Official validator/scoring code reviewed.
- [ ] Work-to-score-to-reward path documented.
- [ ] Scoring cadence and submission window documented.
- [ ] Disqualification and pruning rules documented.
- [ ] Eligibility requirements satisfied.

## Technical Fit

- [ ] Dedicated GPU requirement compatible.
- [ ] CPU, RAM, disk, and bandwidth measured.
- [ ] Docker/native dependencies reviewed.
- [ ] Public endpoint requirement compatible.
- [ ] Uptime and latency requirement compatible.
- [ ] Paid dependencies identified.

## Simulation

- [ ] Closest official free test completed.
- [ ] Representative task passed.
- [ ] Validator schema matched.
- [ ] Failure/restart behavior understood.
- [ ] Test limitations versus mainnet documented.

## Economics

- [ ] Registration burn below approved maximum.
- [ ] API cost includes rejected work.
- [ ] Infrastructure and compute cost measured.
- [ ] P10, P50, and P90 modeled.
- [ ] P50 net PnL positive.
- [ ] P50 break-even below operator limit.
- [ ] Reward concentration reviewed.

## Security

- [ ] No seed phrase in repo, prompt, `.env`, or logs.
- [ ] Coldkey workstation isolated.
- [ ] Dedicated or intentionally selected hotkey.
- [ ] Offline backup verified.
- [ ] Miner host contains no coldkey material.
- [ ] Exact transaction details prepared.

## Human Gate

- [ ] `bts-miner assess` returns `GO-REGISTER`.
- [ ] Profile is not an example.
- [ ] Human approved the exact network, netuid, hotkey, burn limit, and fee.
- [ ] Installed BTCLI help was checked immediately before signing.

If one critical item fails, return to `RESEARCH`, `GO-DEMO`, `WAIT`, or
`NO-GO`.
