# TauNinja Adapter

This is a file-based Bittensor research contract, not a claim of an official
TauNinja integration.

## Research Request

```text
Collect fresh, public evidence for one subnet:
- current identity and netuid
- subnet emission and miner-side allocation
- active validators and miners
- positive incentive population
- registration state and burn
- official miner and validator repository
- scoring cadence and hard gates

Do not access a wallet or execute a transaction. Return sources, timestamp or
block, unknowns, and a sanitized profile compatible with bts-miner assess.
```

## Local Decision

```bash
bts-miner --json assess <PROFILE>
bts-miner report <PROFILE>
```

The local CLI remains the deterministic policy layer. A research result cannot
override missing evidence, negative P50 economics, security failure, or the
human capital gate.

After discovering a public repository, run:

```bash
bts-miner --json repo-audit <PUBLIC_GITHUB_URL> --netuid <NETUID>
```

Public discovery and bounded static analysis may continue automatically. Stop
for approval before code execution, dependency installation, credential use,
GitHub writes, deployment, registration, or spend.
