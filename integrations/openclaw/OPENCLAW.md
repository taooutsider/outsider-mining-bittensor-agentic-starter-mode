# OpenClaw Adapter

This is a portable workflow contract, not an official OpenClaw plugin.

## Suggested Steps

```text
doctor
-> local demo
-> chain evidence
-> repository audit
-> sanitized profile
-> assessment
-> report
-> human gate
```

Use shell tasks:

```bash
bts-miner --json doctor
bts-miner --json demo
bts-miner --json repo-audit <PUBLIC_GITHUB_URL> --netuid <NETUID>
bts-miner --json assess <PROFILE>
bts-miner report <PROFILE>
```

## Automation Rules

- Research jobs are read-only.
- Public metadata refreshes and bounded static repository audits may run
  automatically.
- Stop for approval before executing downloaded code, installing dependencies,
  using credentials, or writing to GitHub.
- Cache evidence with timestamp and source.
- Expire chain evidence rather than silently reusing it.
- Do not store wallet or API secrets in workflow definitions.
- Do not retry paid calls without a bounded cost policy.
- Do not convert `GO-REGISTER` into an automated transaction.
- Alert a human only for material evidence changes, blockers, or approvals.
