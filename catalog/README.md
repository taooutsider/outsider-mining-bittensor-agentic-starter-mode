# No-GPU-Path Case Studies

This catalog preserves five subnet repositories previously researched as
possible laptop, agent, API, contribution, or CPU-oriented mining paths. It is
a reproducible starting point, not a current recommendation list.

Every entry was refreshed with `bts-miner repo-audit` at a recorded commit. The
audit was static: it did not execute repository code, use a wallet, query
private data, register a miner, or prove current emissions or profitability.

Machine-readable evidence is in
[`no-gpu-case-studies.json`](no-gpu-case-studies.json).

## Snapshot

| Netuid | Repository at audit time | Previously researched path | Static GPU result | Status |
|---:|---|---|---|---|
| 71 | [leadpoet/leadpoet](https://github.com/leadpoet/leadpoet) | API-backed sales-intelligence agent | Strong CUDA signal detected in the current repository | Revalidate |
| 74 | [entrius/gittensor](https://github.com/entrius/gittensor) | GitHub contribution and pull-request scoring | ML reference; dedicated GPU not proven | Revalidate |
| 82 | [SN-Hermes/hermes-subnet](https://github.com/SN-Hermes/hermes-subnet) | API/tool agent | ML references; dedicated GPU not proven | Revalidate |
| 100 | [BaseIntelligence/agent-challenge](https://github.com/BaseIntelligence/agent-challenge) | Competitive agent submission | ML references; dedicated GPU not proven | Revalidate |
| 107 | [minos-protocol/minos_subnet](https://github.com/minos-protocol/minos_subnet) | CPU/Docker genomic task | ML references; dedicated GPU not proven | Revalidate |

The former SN100 URL redirected from
`PlatformNetwork/term-challenge` to
`BaseIntelligence/agent-challenge`. Repository redirects are material evidence
that subnet identity must be checked again.

SN71 currently contains a strong CUDA signal in its repository. That does not
prove every miner path needs a GPU, but it invalidates any automatic no-GPU
approval. A human must locate the deployed miner and scoring path before a
demo.

## Revalidation Workflow

For each candidate:

1. Confirm the current netuid identity and official repository from current
   subnet evidence.
2. Refresh the repository snapshot:

   ```bash
   bts-miner repo-audit https://github.com/owner/repository \
     --netuid 1 \
     --profile-out candidate.profile.json \
     --report-out candidate.audit.md
   ```

3. Add fresh chain evidence for subnet emissions, miner-side allocation,
   validators, active miners, positive incentive, registration, and burn.
4. Manually verify the miner entrypoint and validator scoring path.
5. Find the closest free demo, testnet, benchmark, or replay.
6. Model API, infrastructure, compute, and burn against P10/P50/P90 reward.
7. Run `bts-miner assess candidate.profile.json`.
8. Ask for human approval before installing or executing code, using
   credentials, writing to GitHub, deploying, registering, or spending.

An agent may discover a newer public repository, repeat the static audit, and
collect read-only evidence automatically. It must explain any identity change
and stop at the first approval gate.

## Interpretation

- `possible_gpu_or_ml_stack` means references were found, but a dedicated-GPU
  miner requirement was not proven.
- `required_signals_detected` means a strong runtime signal such as CUDA was
  found. It is a blocker until path-specific review resolves it.
- `REVALIDATE_BEFORE_USE` means no current chain, eligibility, reward, or PnL
  conclusion is attached to the repository snapshot.
- Absence of a signal is not proof that a requirement is absent.
