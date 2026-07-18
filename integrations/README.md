# Agent Integrations

These adapters apply one operating contract across coding-agent tools. They do
not provide credentials, wallet access, an MCP server, or an official vendor
plugin.

## Shared Workflow

Every agent must:

1. Run `bts-miner doctor`.
2. Run `bts-miner demo`.
3. Confirm the current subnet identity and official repository.
4. Run `bts-miner --json repo-audit <PUBLIC_GITHUB_URL> --netuid <NETUID>`.
5. Inspect miner and validator/scoring code.
6. Create a sanitized JSON evidence profile.
7. Run `bts-miner assess`.
8. Run `bts-miner report`.
9. Stop at `GO-REGISTER` for explicit human approval.

## Shared Boundaries

- No seed phrase or private key in context.
- No wallet-file reads.
- No registration, transfer, stake, swap, or API purchase.
- No public deployment, pull request, issue, or access request without approval.
- Public metadata refresh and bounded static repository analysis may run
  automatically; code execution, dependency installation, credentials, and
  GitHub writes require approval.
- No claim that a running process is earning.
- No stale chain data presented as current.

## Native Files

- Codex automatically benefits from the repository root [`AGENTS.md`](../AGENTS.md).
- Claude Code automatically benefits from the repository root [`CLAUDE.md`](../CLAUDE.md).
- Cursor can use [`.cursor/rules/bittensor-mining-starter.mdc`](../.cursor/rules/bittensor-mining-starter.mdc).

## Portable Adapters

- [Codex](codex/AGENTS.md)
- [Claude](claude/CLAUDE.md)
- [Cursor](cursor/RULES.md)
- [OpenClaw](openclaw/OPENCLAW.md)
- [TauNinja](tauninja/TAUNINJA.md)

The portable files can be attached to a task when a tool does not
automatically load repository instructions.
