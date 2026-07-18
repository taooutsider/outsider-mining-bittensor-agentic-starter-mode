# Cost and PnL

Gross subnet emission is not miner profit.

## Costs

Track:

- Registration burn and transaction fee.
- API calls for accepted and rejected work.
- Server, bandwidth, storage, and monitoring.
- CPU or GPU compute.
- Human qualification and maintenance time.
- Opportunity cost of locked or exposed capital.
- TAO and subnet-alpha price risk.

## Reward Distribution

Inspect:

- Total active miners.
- Miners with positive incentive.
- Miners with positive reward.
- Top-1 and top-10 concentration.
- Median positive reward.
- Zero-reward population.
- Pruning or deregistration cadence.

Do not use the top miner as the expected new-miner result.

## Starter Model

```text
daily_reward_usd = daily_reward_tao * tao_price_usd

daily_recurring_cost =
    daily_api_cost
  + daily_infrastructure_cost
  + daily_compute_cost

daily_amortized_burn =
    registration_burn_usd / amortization_days

daily_net_pnl =
    daily_reward_usd
  - daily_recurring_cost
  - daily_amortized_burn
```

Break-even uses operating net before burn amortization:

```text
break_even_days =
    registration_burn_usd
    / (daily_reward_usd - daily_recurring_cost)
```

If operating net is zero or negative, break-even is `never`.

## Scenarios

- `P10`: weak but plausible performance.
- `P50`: conservative median expectation.
- `P90`: strong performance, never the default forecast.

Run:

```bash
bts-miner report candidate.json
```

The default decision blocks registration when P50 net PnL is not positive or
P50 break-even exceeds the operator limit. A negative P10 is reported as a
downside warning.
