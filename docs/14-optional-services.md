# Optional APIs and Infrastructure

No provider is required by this starter. Use a service only when current
official miner code requires the capability and a free test proves the unit
economics.

| Capability | Public examples | Cost question |
|---|---|---|
| LLM inference | Chutes, OpenRouter, provider-direct APIs | Cost per accepted and rejected answer |
| Search/retrieval | Search APIs, custom search engines | Queries per validator request |
| Web extraction | Firecrawl, Scrapingdog, self-hosted extraction | Pages, credits, retries, blocked domains |
| Blockchain indexing | The Graph, public RPC/indexers | Query volume and latency |
| Bittensor analytics | TaoStats, TAO.app, BTCLI/SDK | Discovery versus chain-source authority |
| Public runtime | VPS, container platform, home public endpoint | Daily uptime, bandwidth, fixed cost |
| Storage | Object storage, persistent disk | Dataset and output retention |
| GPU fallback | Spot GPU or inference endpoint | Revenue-proven job cost only |

Examples are not endorsements and provider compatibility is not implied.

## Provider Gate

Before purchasing:

1. Locate the exact call in miner code.
2. Confirm accepted models, endpoint shape, timeout, and rate limits.
3. Run one free or minimal-cost representative task.
4. Measure calls per valid response.
5. Include retries and rejected work.
6. Set a daily budget and hard alert.
7. Confirm the validator score can create reward.

## Credential Rules

- Keep keys outside Git.
- Prefer environment variables or a secret manager.
- Never pass keys in CLI flags.
- Scope keys to minimum permissions.
- Set provider-side budgets where available.
- Revoke test keys after accidental exposure.
- Do not add real values to evidence profiles.

The public `.env` template contains blank optional variable names only.
