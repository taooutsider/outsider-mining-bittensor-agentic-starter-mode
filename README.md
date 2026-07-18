# Outsider Mining: Bittensor Agentic Starter Mode

**Version 1.1.0** | Learn, test, and evaluate Bittensor mining paths before risking TAO

This is a free, community-oriented starter for people who want to explore
Bittensor subnet mining with a laptop, command-line tools, or AI coding agents
instead of a dedicated GPU.

It gives you a reproducible process and a safety-bounded CLI. The local
environment, demo, assessment, and report commands are offline. The optional
repository audit makes read-only requests to public GitHub repositories. The
starter does **not** provide a universal miner, a private strategy, or a profit
guarantee. Every subnet has its own miner code, validator logic, eligibility
rules, runtime, and economics.

> **Core rule:** no evidence, no registration. A running process is not proof
> of mining, and subnet emission is not proof that a new miner will be paid.

## Start Without a Wallet

The first run uses no wallet, no API key, no TAO, no GPU, and no network call.

```bash
git clone https://github.com/taooutsider/outsider-mining-bittensor-agentic-starter-mode.git
cd outsider-mining-bittensor-agentic-starter-mode

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .

bts-miner doctor
bts-miner demo
```

The demo sends a deterministic task to a local reference agent, validates the
response, and assigns a score. It explicitly reports what it does **not**
prove: mainnet eligibility, validator acceptance, incentive, emission, or
profitability.

Now assess the fictional example:

```bash
bts-miner assess examples/profile.no-gpu-task.example.json
bts-miner report examples/profile.no-gpu-task.example.json
```

The example can never authorize registration because it is marked
`"example_only": true`.

## What "No GPU" Means

No dedicated GPU does not mean no compute, no cost, or universal subnet access.
The starter helps separate technically compatible paths from poor fits.

| Mining path | Typical work | Laptop fit | Common hidden gate |
|---|---|---:|---|
| Agent/task | Code, structured answers, research, benchmark submissions | High | Quality competition, API cost, task windows |
| Repository contribution | Issues, patches, pull requests, verified contributions | High | Account age, contribution rules, review quality |
| CLI/public benchmark | Short deterministic jobs or submissions | Medium-high | Dataset, Docker, storage, deadline |
| Axon/API service | Serve validator requests from an endpoint | Conditional | Public IP, uptime, latency, paid dependencies |
| CPU burst | Occasional local computation | Conditional | Runtime, memory, storage, sustained load |
| GPU inference/training | Model inference, training, media generation | Poor | Dedicated GPU or paid GPU rental |

The tool rejects a candidate when its audited requirements conflict with the
operator profile. It does not pretend an incompatible subnet is "almost ready."

## The Mining Proof Chain

```mermaid
flowchart LR
    A["Fresh chain state"] --> B["Official miner + validator code"]
    B --> C["Free local/testnet simulation"]
    C --> D["Valid work"]
    D --> E["Validator score"]
    E --> F["Positive incentive"]
    F --> G["On-chain reward"]
    G --> H["Positive net PnL"]
```

Each link requires separate evidence. Registration and process uptime are
intermediate states, not success.

## CLI

The CLI is read-only. `doctor`, `demo`, `assess`, and `report` are offline.
`repo-audit` makes bounded public GitHub requests but never executes downloaded
code. The CLI intentionally has no `register`, `stake`, `transfer`, or
wallet-import command.

### `doctor`

Checks the local environment without inspecting wallet files:

```bash
bts-miner doctor
bts-miner --json doctor
```

BTCLI is optional for the offline demo. Current official Bittensor guidance
supports BTCLI on Python 3.9-3.12, while this starter itself supports Python
3.10 or newer. A separate Python 3.12 environment is the least surprising
choice for BTCLI.

### `demo`

Runs the local miner-to-validator simulation:

```bash
bts-miner demo
bts-miner --json demo
bts-miner demo --variant invalid
```

The invalid variant demonstrates how a validator rejects an incorrect
response.

### `repo-audit`

Downloads one public GitHub repository archive into a temporary directory and
performs bounded static analysis without extracting or executing subnet code:

```bash
bts-miner repo-audit https://github.com/entrius/gittensor \
  --netuid 74 \
  --profile-out sn74.profile.json \
  --report-out sn74.audit.md

bts-miner assess sn74.profile.json
```

No GitHub token is required for public repositories. Unauthenticated GitHub API
rate limits still apply. The audit records the canonical URL, default branch,
commit SHA, and timestamp; identifies likely miner, validator, scoring, API,
GPU, port, uptime, eligibility, Docker, dependency, and install-script signals;
and creates sanitized JSON and Markdown outputs.

The generated assessment is intentionally conservative. Static pattern matches
do not prove that a repository is official, that a no-GPU path works, that
registration is open, or that mining is profitable. The expected initial state
is `RESEARCH`.

See the [repository-audit CLI guide](docs/15-repository-audit-cli.md) and the
[historical case-study catalog](catalog/README.md).

### `assess`

Classifies one JSON evidence packet:

```bash
cp examples/profile.template.json candidate.json
bts-miner assess candidate.json
bts-miner --json assess candidate.json
```

Do not put wallet addresses, key material, API keys, private endpoints, or
personal account data in the profile.

### `report`

Produces a human-readable decision and PnL report:

```bash
bts-miner report candidate.json
bts-miner --json report candidate.json
```

JSON commands use a stable envelope:

```json
{
  "schema_version": 1,
  "command": "assess",
  "ok": true,
  "data": {},
  "errors": []
}
```

Errors under `--json` are machine-readable and never include credentials.

## Decision States

| State | Meaning | Allowed next action |
|---|---|---|
| `RESEARCH` | Required evidence is missing or stale | Read-only investigation |
| `GO-DEMO` | A relevant free test still needs to pass | Local/testnet simulation |
| `WAIT` | A temporary chain, emission, scoring, or eligibility blocker exists | Recheck at a defined time |
| `NO-GO` | Structural mismatch or negative economics | Do not spend |
| `GO-REGISTER` | Evidence passed | Request explicit human approval |
| `LIVE-UNPROVEN` | Registered/running, but the reward chain is incomplete | Diagnose before scaling |
| `LIVE-PROVEN` | Valid work through reward is proven | Optimize score and net PnL |

The CLI always returns `"capital_action_allowed": false`. `GO-REGISTER` is an
approval gate, not transaction authorization.

## Evidence Required

A real assessment must contain:

- Fresh chain state with timestamp or block.
- Active subnet emission and active miner-side allocation.
- Active validator/scoring path.
- More than one participating miner and evidence of positive incentive.
- Current registration availability and burn.
- Current official repository.
- Miner entrypoint and validator scoring code review.
- Dedicated GPU, CPU, memory, storage, Docker, public IP, uptime, API, stake,
  whitelist, account-age, KYC, or platform requirements.
- Closest available free demo, testnet, replay, or benchmark.
- P10, P50, and P90 reward assumptions.
- Recurring API, infrastructure, compute, and registration costs.

Dashboards are useful for discovery. They are not substitutes for fresh chain
state and current validator code.

## Wallet Boundary

The starter uses three security zones:

1. **Research workstation:** public data only; no private keys.
2. **Coldkey workstation:** registration and other high-value actions.
3. **Hotkey miner host:** only the operational hotkey required by the audited
   subnet.

The coldkey must not be placed on a machine running untrusted miner
dependencies. Never put a mnemonic in a prompt, `.env`, issue, log, or evidence
profile.

## Learning Paths

1. [Install and run the local demo](docs/10-local-demo.md).
2. [Understand no-GPU mining paths](docs/09-no-gpu-mining-paths.md).
3. [Build a candidate evidence packet](docs/03-subnet-selection.md).
4. [Run the bounded repository-audit CLI](docs/15-repository-audit-cli.md).
5. [Audit the miner and validator repository](docs/12-repository-audit.md).
6. [Model costs and PnL](docs/07-cost-and-pnl.md).
7. [Use the mainnet readiness checklist](docs/13-mainnet-checklist.md).

Complete documentation:

| Guide | Purpose |
|---|---|
| [Scope and principles](docs/00-scope-and-principles.md) | Promise and limits |
| [Prerequisites](docs/01-prerequisites.md) | Beginner setup |
| [Wallet security](docs/02-wallet-security.md) | Key separation |
| [Subnet selection](docs/03-subnet-selection.md) | Evidence packet |
| [Registration](docs/04-registration.md) | Human-gated mainnet step |
| [Run a miner](docs/05-run-miner.md) | Mechanism-specific launch |
| [Monitoring](docs/06-monitoring-and-incident-response.md) | Reward-chain diagnosis |
| [Cost and PnL](docs/07-cost-and-pnl.md) | Conservative economics |
| [Troubleshooting](docs/08-troubleshooting.md) | First-failed-link method |
| [No-GPU paths](docs/09-no-gpu-mining-paths.md) | Technical fit |
| [Local demo](docs/10-local-demo.md) | Zero-cost practice |
| [Agent contract](docs/11-agent-operating-contract.md) | Safe AI-agent use |
| [Repository audit](docs/12-repository-audit.md) | Miner/validator code review |
| [Mainnet checklist](docs/13-mainnet-checklist.md) | Final go/no-go |
| [Optional services](docs/14-optional-services.md) | API and infrastructure categories |
| [Repository-audit CLI](docs/15-repository-audit-cli.md) | Safe public GitHub static analysis |
| [Case-study catalog](catalog/README.md) | Five timestamped paths to revalidate |

## Agent Compatibility

The repository is file-based and can be used by coding agents that can read
Markdown, JSON, Python, and shell commands.

| Platform | Adapter |
|---|---|
| Codex | [`integrations/codex/AGENTS.md`](integrations/codex/AGENTS.md) |
| Claude | [`integrations/claude/CLAUDE.md`](integrations/claude/CLAUDE.md) |
| Cursor | [`integrations/cursor/RULES.md`](integrations/cursor/RULES.md) |
| OpenClaw | [`integrations/openclaw/OPENCLAW.md`](integrations/openclaw/OPENCLAW.md) |
| TauNinja | [`integrations/tauninja/TAUNINJA.md`](integrations/tauninja/TAUNINJA.md) |

These are portable operating contracts, not claims of official plugins or
endorsement.

## Quality Checks

```bash
make doctor
make demo
make repo-audit REPO=https://github.com/entrius/gittensor NETUID=74
make assess
make report
make audit
```

`make audit` runs:

- Python syntax checks without writing bytecode.
- Standard-library unit tests.
- Repository-local Markdown link checks.
- Public-safety scanning for likely credentials, wallet addresses, personal
  paths, and private project identities.

## Repository Layout

```text
.
|-- src/bittensor_mining_starter/  Offline CLI
|-- tests/                          Unit and behavior tests
|-- labs/local-agent-task/          No-wallet local lab
|-- examples/                       Sanitized JSON evidence profiles
|-- catalog/                        Timestamped case studies to revalidate
|-- docs/                           Beginner and operational guides
|-- integrations/                   Agent operating contracts
|-- scripts/                        Read-only checks
|-- templates/                      Sanitized configuration templates
`-- .github/                        CI and community templates
```

## Official References

- [Install BTCLI](https://docs.learnbittensor.org/getting-started/install-btcli)
- [BTCLI reference](https://docs.learnbittensor.org/btcli)
- [Miner's Guide to BTCLI](https://docs.learnbittensor.org/miners/miners-btcli-guide)
- [BTCLI permissions](https://docs.learnbittensor.org/btcli/btcli-permissions)
- [Wallets, coldkeys, and hotkeys](https://docs.learnbittensor.org/keys/wallets)
- [Coldkey and hotkey workstation security](https://docs.learnbittensor.org/keys/coldkey-hotkey-security)
- [Mining and validating on localnet](https://docs.learnbittensor.org/local-build/mine-validate)
- [GitHub: get a repository](https://docs.github.com/en/rest/repos/repos#get-a-repository)
- [GitHub: download a repository archive](https://docs.github.com/en/rest/repos/contents#download-a-repository-archive-tar)
- [GitHub REST API rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api)

Always verify the installed BTCLI help and current official subnet repository
before using a command.

## Public-Safety Boundary

Safe to publish:

- Generic methods and scorecards.
- Sanitized example profiles.
- Public chain evidence with timestamps.
- Official repository links.
- Benchmark results without private strategy.

Keep private:

- Seed phrases, private keys, keyfiles, wallet backups, and wallet addresses.
- API keys, access tokens, cookies, and private endpoints.
- Personal transaction history.
- Proprietary prompts, datasets, ranking logic, and competitive improvements.

See [SECURITY.md](SECURITY.md) before opening an issue.

## Limitations

- A local demo proves tool behavior, not mainnet revenue.
- A testnet integration proves compatibility, not profitability.
- Subnet ownership, code, emissions, eligibility, and economics can change.
- Registration burn is a sunk cost.
- UIDs can be recycled or deregistered.
- Historical top-miner rewards are not a realistic new-miner forecast.
- Repository-audit signals are heuristics, not a security certification or
  manual code review.
- A public GitHub URL is not treated as the current official subnet repository
  until current subnet evidence links the two.

This repository is educational and operational material, not financial advice.

## License

[MIT](LICENSE)
