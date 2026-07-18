# Local No-Wallet Demo

## What It Teaches

The demo models four steps:

```text
task -> miner response -> validator acceptance -> score
```

It uses a fictional candidate dataset and a deterministic local reference
agent. It does not connect to Bittensor.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .

bts-miner doctor
bts-miner demo
```

Expected human output:

```text
Demo: PASS
Validator accepted: true
Score: 1.0
On-chain reward: 0 TAO (local simulation)
```

Inspect the full machine-readable proof:

```bash
bts-miner --json demo
```

The response contains:

- Challenge ID and input digest.
- Miner response.
- Validator schema check.
- Accepted state.
- Score.
- Zero wallet/API/infrastructure cost.
- Proven and unproven reward-chain links.

## Observe Failure

```bash
bts-miner demo --variant invalid
```

The validator rejects a schema-valid but incorrect response and assigns score
zero. This demonstrates why process uptime alone has no economic value.

## Move to a Candidate

```bash
cp examples/profile.template.json candidate.json
bts-miner assess candidate.json
```

The initial result is `RESEARCH`. Fill missing evidence from read-only chain
sources and current official code. Do not change unknown values merely to
obtain a more favorable decision.

## What the Demo Cannot Prove

- Registration or eligibility.
- Mainnet validator behavior.
- Competition quality.
- Incentive or emission.
- API unit cost.
- Profitability.

Use an official subnet demo, testnet, benchmark, or recorded request replay for
the next level of evidence.
