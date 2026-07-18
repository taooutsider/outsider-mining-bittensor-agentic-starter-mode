# Local Agent Task Lab

This lab is implemented by:

- `bittensor_mining_starter.demo`
- `bts-miner demo`

It is intentionally embedded in the installed package so it works from any
directory without downloading a fixture.

## Challenge

The local validator supplies four fictional candidates. The reference agent
must:

1. Keep candidates with active emission.
2. Reject candidates requiring a dedicated GPU.
3. Keep candidates with positive estimated daily margin.
4. Sort the valid result by margin.

## Validator

The validator checks:

- Exact response keys.
- Field types.
- Correct candidate selection.
- Correct margin.
- Correct ordering.

An accepted response receives local score `1.0`; an incorrect response receives
`0.0`.

## Run

```bash
bts-miner --json demo
bts-miner demo --variant invalid
```

## Safety

The lab:

- Does not import Bittensor.
- Does not inspect wallets.
- Does not call a network.
- Does not use API keys.
- Does not claim TAO reward.
- Does not model a specific real subnet.
