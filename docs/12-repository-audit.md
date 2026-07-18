# Miner and Validator Repository Audit

## Start With the Bounded CLI

Before cloning or executing an unfamiliar repository, run:

```bash
bts-miner repo-audit https://github.com/owner/repository \
  --netuid 1 \
  --profile-out candidate.profile.json \
  --report-out candidate.audit.md
```

The command downloads a public archive into a temporary directory, reads
selected text files without extraction, never executes target code, and
produces sanitized JSON and Markdown. It records the canonical repository,
default branch, commit SHA, and UTC timestamp. See the complete
[repository-audit CLI guide](15-repository-audit-cli.md).

## Confirm the Repository

Before cloning, verify the repository from current official subnet channels or
on-chain identity. Subnet names and ownership can change.

Record:

- Repository URL.
- Default branch.
- Commit SHA.
- Release or tag.
- Verification timestamp.
- Evidence linking the repository to the current subnet.

## Continue With Manual Code Review

```bash
git grep -n -i -E \
  'miner|validator|reward|incentive|score|weight|whitelist|eligibility|register|burn|epoch|tempo|challenge|task|submit|timeout|axon|api_key|stake|collateral|account_age|testnet|benchmark|demo'
```

Do not stop at the README.

Do not execute the repository merely to inspect it. Clone into an isolated
research directory only after the static report is understood, and obtain
explicit approval before installing dependencies or running code.

## Miner Review

Identify:

- Actual executable entrypoint.
- Request or submission schema.
- Wallet/hotkey use.
- Network calls.
- Paid APIs.
- File downloads.
- Docker images.
- Native binaries.
- CPU/GPU/RAM/disk requirements.
- Public ports.
- Retry behavior.
- Logging of sensitive data.

## Validator Review

Identify:

- How miners are selected or queried.
- Response validation.
- Score formula.
- Normalization and penalties.
- Timeout and latency handling.
- Duplicate/spam checks.
- Weight-setting cadence.
- Challenge close/evaluation timing.
- Eligibility and exclusion.
- Version mismatch behavior.

Write the complete path:

```text
miner action
-> validator input/schema validation
-> score
-> normalized weight
-> on-chain incentive
-> reward
```

If one link cannot be located, the assessment remains `RESEARCH`.

## Dependency Safety

Before running code:

- Inspect install scripts.
- Review Dockerfiles and images.
- Check packages for direct Git URLs.
- Avoid running as root.
- Use a disposable virtual environment.
- Keep coldkey material off the host.
- Use placeholder/test credentials first.
- Record network endpoints and subprocesses.

## Free-Test Evidence

Save:

- Exact command.
- Commit SHA.
- Test fixture or dataset.
- Result.
- Runtime.
- Peak memory and storage.
- API calls and cost.
- Expected validator schema.
- Known differences from mainnet.
