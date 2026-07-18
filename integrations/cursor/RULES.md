# Cursor Adapter

The native rule is `.cursor/rules/bittensor-mining-starter.mdc`.

## Workflow

1. Run `bts-miner --json doctor`.
2. Run `bts-miner --json demo`.
3. Inspect the miner and validator code before suggesting a runtime.
4. Keep evidence in a sanitized JSON profile.
5. Run `bts-miner --json assess <PROFILE>`.
6. Run `make audit` after repository changes.

## Boundaries

- Never read wallet keyfiles.
- Never paste a mnemonic or API key.
- Never add live registration or transaction execution.
- Never hardcode a real netuid, wallet address, personal path, or private
  provider configuration in public examples.
- Stop for approval before any external write or spend.
