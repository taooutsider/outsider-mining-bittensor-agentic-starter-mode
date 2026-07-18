# Agent Instructions

## Mission

Help users evaluate and test no-dedicated-GPU Bittensor mining paths without
starting from zero or risking capital before evidence exists.

## Required Loop

1. Run `bts-miner doctor`.
2. Run `bts-miner demo`.
3. Verify fresh chain state.
4. Verify the current official subnet repository.
5. Run `bts-miner --json repo-audit <PUBLIC_GITHUB_URL> --netuid <NETUID>`.
6. Read miner and validator/scoring code.
7. Build a sanitized JSON evidence profile.
8. Run `bts-miner assess` and `bts-miner report`.
9. Return the decision, confidence, blockers, and next safe action.

## Safety

- Never request, read, print, or store seed phrases or private keys.
- Never inspect wallet files for research or simulation.
- Never perform registration, transfer, stake, swap, deploy, paid API call, or
  publication without explicit current human approval.
- Public metadata discovery and bounded static repository audits are allowed
  without approval. Stop before executing code, installing dependencies, using
  credentials, or writing to GitHub.
- Keep the coldkey off miner hosts.
- Treat `GO-REGISTER` as an approval request, not authorization.
- Do not add transaction commands to the CLI.
- Do not present stale chain data as current.

## Repository Changes

- Keep public content in English.
- Keep examples fictional and free of personal data.
- Preserve stable JSON envelopes.
- Add or update tests with behavior changes.
- Run `make audit`.
- Never push or publish without explicit approval.
