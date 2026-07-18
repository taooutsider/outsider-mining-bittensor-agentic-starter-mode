# Wallet Security

## The Starter Does Not Need a Wallet

Run `doctor`, `demo`, `assess`, and `report` without loading any Bittensor
wallet. Evidence profiles must not contain wallet addresses or private data.

## Three Workstations

| Zone | Material | Typical work |
|---|---|---|
| Research workstation | Public data only | Chain inspection, repo audit, simulation, PnL |
| Coldkey workstation | Coldkey custody | Create hotkeys, register, move funds, manage stake |
| Miner host | Operational hotkey only | Sign and serve subnet-specific miner work |

The coldkey should never be present on a miner host that runs untrusted
dependencies, containers, models, or scripts.

## Coldkey and Hotkey

- The coldkey controls valuable operations.
- The hotkey identifies and operates a miner or validator.
- A hotkey can register on multiple subnets, but dedicated hotkeys simplify
  accounting and incident response.
- Losing a hotkey can damage miner reputation and operation even when it cannot
  directly transfer coldkey funds.

## Never Store

- Mnemonics or seed phrases.
- Raw private keys.
- Secret-bearing wallet JSON.
- Wallet backup archives.
- API keys or tokens.
- Personal wallet addresses in public examples.

Do not put them in:

- Chat or agent prompts.
- `.env` committed to Git.
- Evidence JSON.
- Issues or pull requests.
- Shell command flags.
- Logs, screenshots, or reports.

## Before a Capital Action

Verify on the coldkey workstation:

1. Network.
2. Current subnet identity and netuid.
3. Coldkey and hotkey names.
4. Hotkey public address.
5. Current registration burn.
6. Maximum acceptable burn.
7. Transaction fee.
8. Evidence packet and free-test result.
9. Offline backup.
10. Explicit human approval for this exact action.

This repository never performs that action automatically.
