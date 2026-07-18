# Run a Miner

There is no universal Bittensor miner command. Run only the current official
entrypoint from the audited repository and branch.

## Launch Types

### Agent or Task Submission

The miner may submit code, an archive, a structured response, or a benchmark
artifact during a defined window.

Prove:

- Submission schema.
- Deadline and retry limit.
- Validator acceptance.
- Score and leaderboard update.

Continuous uptime may not be required.

### Repository Contribution

The miner may earn through accepted issues, patches, pull requests, or verified
contributions.

Prove:

- Eligible account and identity.
- Contribution rules.
- Review and scoring criteria.
- Mapping from accepted work to on-chain weights.

### Axon or API Service

The miner may serve signed requests:

```bash
python -m <official_miner_entrypoint> \
  --wallet.name <COLDKEY_NAME> \
  --wallet.hotkey <HOTKEY_NAME> \
  --subtensor.network finney \
  --netuid <NETUID> \
  --axon.port <PORT>
```

This is a shape, not a guaranteed command. Confirm flags in the official
repository. Public IP, port forwarding, low latency, or continuous uptime are
required only when the mechanism proves they are required.

### Benchmark or CPU Job

The miner may run a bounded local job and submit its output.

Measure:

- CPU time and utilization.
- Peak memory.
- Storage and download size.
- Runtime per accepted result.
- Deadline and retry behavior.

## Launch Proof Order

1. Process or submission starts.
2. Required dependencies load.
3. One representative task arrives or is created.
4. Output matches the validator schema.
5. Validator accepts the work.
6. Score becomes positive.
7. Incentive becomes positive.
8. Reward becomes positive.
9. Net PnL becomes positive.

Scale only after the first failed link is identified and corrected.
