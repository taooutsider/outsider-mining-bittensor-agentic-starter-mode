# Contributing

Contributions should make no-GPU Bittensor mining research safer, clearer, or
more reproducible.

## Set Up

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .
make audit
```

## Good Contributions

- Improve deterministic CLI behavior.
- Add tests for a decision gate.
- Clarify current official BTCLI usage.
- Add a sanitized, fictional example.
- Improve miner/validator audit checklists.
- Fix accessibility, beginner flow, or cross-platform behavior.

Subnet-specific case studies must include current public sources, timestamps,
and a clear statement that the evidence can expire.

## Do Not Submit

- Wallet addresses, mnemonics, keyfiles, or private keys.
- API keys, tokens, cookies, or private endpoints.
- Personal transaction history.
- Private prompts, datasets, or competitive strategies.
- Low-quality automated pull requests.
- Profit promises.
- Live registration, transfer, stake, or swap execution.

## Tests

Run:

```bash
make audit
bts-miner --json doctor
bts-miner --json demo
```

Behavior changes require tests. JSON output changes must preserve the stable
envelope or document a schema-version change.

## Pull Request Checklist

- [ ] The change is reproducible.
- [ ] Public content is in English.
- [ ] Examples are fictional and sanitized.
- [ ] No wallet or credential material is present.
- [ ] No real capital action was executed.
- [ ] Tests cover behavior changes.
- [ ] `make audit` passes.
- [ ] Documentation matches the implementation.

## Commit Style

- `feat:` new capability
- `fix:` bug fix
- `docs:` documentation
- `test:` test coverage
- `chore:` maintenance
