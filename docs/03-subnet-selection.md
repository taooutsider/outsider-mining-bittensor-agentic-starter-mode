# Subnet Selection

## Discovery Is Not Approval

Analytics dashboards, social posts, and directory listings are useful for
finding candidates. A candidate advances only after current chain state and
official mechanism code agree.

Use sources in this order:

1. Current on-chain state through BTCLI or the Bittensor SDK.
2. Current official miner and validator repository.
3. Official subnet documentation and releases.
4. Public analytics for discovery and cross-checking.
5. Community posts as unverified leads.

Record a UTC timestamp or block with every live observation.

## Chain Gate

Confirm:

- Expected subnet identity still owns the netuid.
- Subnet emission is active.
- Miner-side allocation is active.
- Validators or the scoring mechanism are active.
- More than one miner participates.
- At least one miner has positive incentive.
- Registration is available.
- Current burn is known.

`256/256` total UIDs is not automatically a blocker. Registration may recycle
an existing UID. The current burn and pruning risk still matter.

## Mechanism Gate

Read the miner entrypoint and validator scoring implementation. Answer:

1. What exact work does a miner produce?
2. What makes a response valid?
3. How does the validator assign score?
4. How does score become incentive and reward?
5. What is the real cadence: request, block, epoch, challenge, or contribution?
6. What disqualifies a miner?
7. Are GPU, CPU, RAM, disk, Docker, Axon, public IP, uptime, API, stake,
   whitelist, account age, KYC, or external-platform status required?
8. Can a new miner satisfy the requirement today?

## Build a Profile

```bash
cp examples/profile.template.json candidate.json
```

Fill only public, sanitized evidence. Never include wallet or credential data.

Then run:

```bash
bts-miner assess candidate.json
bts-miner report candidate.json
```

## Configurable Score

The optional score is:

```text
0.35 * reward_potential
- 0.25 * recurring_cost
- 0.15 * setup_effort
- 0.15 * operational_risk
+ 0.10 * infrastructure_fit
```

Each input is operator-defined on a 0-10 scale. It helps rank candidates but
does not override a failed chain, eligibility, security, or economics gate.
