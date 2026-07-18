# Registration Runbook

Registration is a capital-risk action. TAO paid for neuron registration is a
sunk cost and the UID can later be recycled or deregistered.

The starter has no registration command.

## Required Decision

Do not continue unless a real profile returns `GO-REGISTER`, the profile is not
an example, and a human approves the exact network, netuid, hotkey, burn limit,
and transaction.

## Permissionless Preflight

Current official BTCLI supports read-only checks such as:

```bash
btcli --version
btcli subnets show --netuid <NETUID> --network finney
btcli subnets metagraph --netuid <NETUID> --network finney
btcli subnets register --help
```

Use `--mechid` when the subnet has multiple mechanisms and the current CLI
requires mechanism selection.

Immediately before approval, record:

```text
Network:
Netuid and current identity:
Evidence timestamp or block:
Current registration burn:
Maximum approved burn:
Coldkey workstation:
Hotkey public identity:
Free-test result:
P50 net PnL:
P50 break-even:
Eligibility evidence:
```

## Human-Executed Registration

The current official command family is:

```bash
btcli subnets register \
  --netuid <NETUID> \
  --wallet-name <COLDKEY_NAME> \
  --hotkey <HOTKEY_NAME> \
  --network finney \
  --safe \
  --tolerance 0.05
```

Check `btcli subnets register --help` on the installed version before signing.
Keep safe registration enabled. Do not add `--unsafe` merely to bypass a
changed burn.

## Post-Transaction Proof

Prove separately:

- Transaction success.
- Exact TAO cost.
- Intended hotkey appears in the correct subnet and mechanism.
- UID assignment.
- Miner runtime uses the same network, netuid, and hotkey.

Registration does not prove valid work or reward.
