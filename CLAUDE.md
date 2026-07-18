# Claude Project Instructions

This repository is a no-wallet, no-GPU Bittensor mining research and simulation
starter.

Before analysis:

```bash
bts-miner doctor
bts-miner demo
```

For a subnet:

1. Verify current chain state and official repository.
2. Read the miner entrypoint and validator scoring code.
3. Record facts, inference, unknowns, and evidence freshness.
4. Fill a sanitized JSON profile.
5. Run `bts-miner assess` and `bts-miner report`.

Never request or inspect seed phrases, keyfiles, wallet backups, API keys, or
private strategy. Never register, stake, transfer, deploy, publish, or spend.
Stop at `GO-REGISTER` for human approval.

When editing this repository, preserve the public English surface and run
`make audit`.
