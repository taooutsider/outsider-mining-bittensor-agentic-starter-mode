# Security Policy

## Supported Version

Security fixes target the current default branch and latest published release.

## Report a Vulnerability

Use the repository's private GitHub Security Advisory channel when available.
Do not include secrets, private keys, wallet backups, or exploit details in a
public issue.

If a secret was committed, revoke or rotate it immediately. Removing it from a
later commit does not remove it from Git history.

## Never Commit

- Seed phrases or mnemonics.
- Private keys.
- Secret-bearing wallet JSON.
- Wallet backup archives.
- API keys, access tokens, cookies, or webhook secrets.
- Personal wallet addresses or transaction history.
- Private endpoints, allowlists, or infrastructure credentials.

## Security Model

- Research and the offline CLI require no wallet.
- Coldkey operations belong on a high-security workstation.
- Miner hosts receive only the operational hotkey they require.
- The coldkey must not be present on a host running untrusted miner code.
- Capital actions require explicit human approval.
- The CLI intentionally provides no chain-write command.

## Dependency Review

Subnet miners are third-party code. Before running one:

- Review install scripts, Dockerfiles, and direct Git dependencies.
- Use a disposable virtual environment or container.
- Do not run as root.
- Start without credentials.
- Record outbound endpoints and subprocesses.
- Keep wallet material off the test host.

## Incident Response

1. Stop the affected runtime.
2. Disconnect or isolate the host.
3. Revoke exposed API credentials.
4. Move or rotate wallet authority from a secure workstation when required.
5. Audit logs, Git history, and process history.
6. Document the proof boundary without publishing secret material.
