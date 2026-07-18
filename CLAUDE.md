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
2. Run `bts-miner --json repo-audit <PUBLIC_GITHUB_URL> --netuid <NETUID>`.
3. Read the miner entrypoint and validator scoring code.
4. Record facts, inference, unknowns, and evidence freshness.
5. Fill a sanitized JSON profile.
6. Run `bts-miner assess` and `bts-miner report`.

Never request or inspect seed phrases, keyfiles, wallet backups, API keys, or
private strategy. Public metadata refresh and bounded static audit may run
automatically. Never execute downloaded code, install its dependencies, use
credentials, write to GitHub, register, stake, transfer, deploy, publish, or
spend without explicit approval. Stop at `GO-REGISTER` for human approval.

When editing this repository, preserve the public English surface and run
`make audit`.
