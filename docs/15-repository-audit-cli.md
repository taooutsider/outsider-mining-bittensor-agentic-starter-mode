# Repository-Audit CLI

`bts-miner repo-audit` performs bounded static analysis of one public GitHub
repository. It is designed for the discovery stage, before installing
dependencies, running a miner, using credentials, or risking capital.

## Run an Audit

```bash
bts-miner repo-audit https://github.com/entrius/gittensor \
  --netuid 74 \
  --profile-out sn74.profile.json \
  --report-out sn74.audit.md

bts-miner assess sn74.profile.json
```

`--netuid` is optional. Output files are created exclusively: the command
refuses to overwrite an existing file or create a partial pair of outputs.

Use `--json` when another agent or tool will consume the complete result:

```bash
bts-miner --json repo-audit https://github.com/owner/repository --netuid 1
```

## What the Command Does

1. Accepts only a public `https://github.com/owner/repository` URL.
2. Reads public repository metadata through the GitHub REST API.
3. Records the requested and canonical URL, default branch, commit SHA,
   archive state, and UTC audit time.
4. Downloads the selected commit archive into a temporary directory.
5. Reads selected text files directly from the archive without extracting it.
6. Searches for bounded miner, validator, scoring, GPU, API, port, uptime,
   eligibility, dependency, Docker, and install-script signals.
7. Deletes the temporary archive when the audit ends.
8. Generates a conservative assessment profile and evaluates it with the same
   engine used by `bts-miner assess`.

The command never imports modules from the target repository, starts a
subprocess from it, installs dependencies, builds an image, or runs a script.

## Built-In Safety Ceilings

| Resource | Maximum |
|---|---:|
| Archive download | 25 MiB |
| Archive members | 10,000 |
| Archive files | 5,000 |
| Uncompressed archive data | 100 MiB |
| Files analyzed | 1,200 |
| Bytes read per file | 512 KiB |

`--max-download-mb` and `--max-files` may lower these ceilings. They cannot
raise them.

Archive member paths are validated before reading. Absolute paths and parent
directory traversal are rejected. Binary and unsupported files are skipped.

## Sanitized Output

The output includes file paths and signal names, not source-code lines.
Potential credential values and wallet-like strings are redacted. Environment
variable names may be reported because they are required to understand API
dependencies; their values are never collected.

The generated profile deliberately leaves these fields unknown:

- Current subnet identity and official-repository linkage.
- Active emission and miner-side allocation.
- Validators, miners, positive-incentive population, registration, and burn.
- Manually verified scoring and work-to-reward path.
- Free-test outcome.
- Operator fit and P10/P50/P90 economics.

Consequently, the normal first result is `RESEARCH`, not `GO-REGISTER`.

## Approval Boundary

An agent may refresh public metadata, repeat this static audit, and collect
read-only chain evidence without approval. It must stop and present its
findings before:

- Executing repository code.
- Installing repository dependencies.
- Using a GitHub credential.
- Creating a fork, issue, or pull request.
- Deploying a miner or opening a public endpoint.
- Using an API key or paid service.
- Registering, staking, transferring, or spending TAO.

## What Static Analysis Cannot Prove

- That the repository is the current official source for a netuid.
- That a detected file is the active miner or validator entrypoint.
- That the validator deploys the scoring code found in the repository.
- That no dedicated GPU is required.
- That registration or mining is currently open.
- That the subnet has miner-side emissions.
- That a new miner can receive positive incentive.
- That expected rewards exceed burn and recurring costs.

Complete the manual [miner and validator repository audit](12-repository-audit.md),
fresh chain evidence, a free test, and a conservative PnL model before seeking
registration approval.

## Public GitHub Access

No GitHub token is required for public repositories. Unauthenticated requests
are still subject to [GitHub REST API rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api).
The command does not read `GITHUB_TOKEN` or another credential automatically.
