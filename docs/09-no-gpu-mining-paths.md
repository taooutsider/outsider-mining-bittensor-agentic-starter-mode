# No-GPU Mining Paths

## Agent and Task Miners

The miner produces structured work rather than continuous model inference.
Examples include:

- Code patches.
- Tool-using agents.
- Research or retrieval answers.
- Structured data transformations.
- Challenge submissions.

Primary competitive factors are output quality, correctness, latency, retry
limits, and validator acceptance. LLM or search API costs may dominate compute.

Good signs:

- Official fixture or public benchmark.
- Clear validator schema.
- Bounded submission windows.
- Measurable accepted-result cost.

Bad signs:

- Hidden evaluation.
- Unbounded paid API calls.
- No active validator or challenge.
- Only top-miner marketing without reward distribution.

## Repository Contribution Miners

The miner earns by producing accepted development work. A coding agent can
help, but the contribution must be real, useful, original, and compliant with
the project's rules.

Check:

- GitHub account age.
- Eligible repositories and issue labels.
- Contribution and anti-spam policy.
- Review quality requirements.
- Whether merged work actually becomes validator weight.

Do not automate low-quality pull requests.

## CLI and Public Benchmark Miners

These miners run bounded tools or benchmarks and submit output. Dedicated GPU
may not be required, but CPU, memory, disk, Docker, and large downloads can
still make the path unsuitable for a laptop.

Measure one complete job before registration.

## Axon and API Miners

These miners serve validator requests from a process. They may be lightweight
locally but require:

- Public endpoint.
- Stable uptime.
- Low latency.
- Rate-limit handling.
- Paid upstream services.
- Request-level cost accounting.

This is a conditional no-GPU fit, not a zero-infrastructure fit.

## CPU Burst Miners

Short CPU jobs can fit a laptop when they are bounded and infrequent. Sustained
100% CPU, large storage, or continuous native compute violates the laptop-first
profile even without a GPU.

## Automatic No-GPU Rejection

Use `NO-GO` for the current operator profile when:

- Dedicated GPU is required.
- Public endpoint is required but unavailable.
- Continuous uptime is required but unavailable.
- API or infrastructure cost exceeds the defined budget.
- P50 net PnL is non-positive.
- Registration burn exceeds the approved limit.

Rejection is not permanent. It means the current mechanism and operator profile
do not fit.
