# Codex Adapter

## First Commands

```bash
bts-miner --json doctor
bts-miner --json demo
```

## Operating Order

1. Read the repository root `AGENTS.md`.
2. Inspect current Git status before editing.
3. Keep research and implementation separate from wallet execution.
4. Use official chain/repository evidence for subnet claims.
5. Create a sanitized profile from `examples/profile.template.json`.
6. Run `bts-miner --json assess <PROFILE>`.
7. Return status, evidence, blocker, confidence, and next safe action.

## Codex Prompt

```text
Audit this subnet for no-dedicated-GPU mining. Work read-only first. Inspect
current chain state, official miner code, and validator scoring code. Build a
sanitized bts-miner JSON profile. Run the local demo and assessment. Do not
access wallets or execute registration, stake, transfer, paid API, deployment,
publication, or other capital action. Stop at GO-REGISTER for approval.
```

## Editing

When improving this starter:

- Keep external content in English.
- Use deterministic tests.
- Preserve JSON output compatibility.
- Do not add a live registration command.
- Run `make audit` before reporting completion.
