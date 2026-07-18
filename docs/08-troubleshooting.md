# Troubleshooting

## `doctor` Warns About Python

The starter supports Python 3.10 or newer. Current official BTCLI guidance
supports Python 3.9-3.12. Keep BTCLI in a separate Python 3.12 environment when
the system Python is newer.

## Miner Runs but Earns Nothing

Check in order:

1. Is the intended hotkey still registered?
2. Is subnet and miner-side emission active?
3. Is the current validator/scoring path active?
4. Is the miner receiving requests or submitting inside the valid window?
5. Does output match the current validator schema?
6. Is the validator accepting it?
7. Is score positive?
8. Is incentive positive?
9. Is reward positive?
10. Is net PnL positive?

Stake is not a universal miner requirement. Check it only when current
mechanism code or official documentation proves that it affects miner
eligibility or scoring.

## No Requests Arrive

Possible mechanism-specific causes:

- Public endpoint is unreachable.
- Axon IP or port is wrong.
- Validator allowlist or discovery has not updated.
- Hotkey is not registered in the intended mechanism.
- Challenge/request window is closed.
- Validator is inactive.
- Access process or eligibility is incomplete.

Do not send an allowlist request until an official process is verified.

## API Spend Without Reward

Stop new paid calls and preserve:

- Request ID.
- Input and redacted output.
- Validator response.
- Accepted/rejected state.
- Score.
- Unit cost.

Determine whether the failure is availability, schema, quality, latency,
eligibility, or missing scoring. Increasing API spend is not a diagnosis.

## `RESEARCH` Never Advances

Use `examples/profile.template.json` and fill every path listed under
`missing_evidence`. Unknown values must remain unknown rather than guessed.

## Registration Command Differs

BTCLI evolves. Run:

```bash
btcli --version
btcli subnets register --help
```

Prefer the installed help and current official reference over an old blog post.
