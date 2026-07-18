#!/usr/bin/env python3
"""Lightweight subnet snapshot (emission-active count only).

If bittensor is unavailable, script exits with a clear message.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--netuids", nargs="+", type=int, required=True)
    parser.add_argument("--network", default="finney")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        import bittensor as bt
    except Exception:
        print("bittensor not installed. Install it before running snapshots.")
        return 1

    subtensor = bt.Subtensor(network=args.network)
    rows = []

    for netuid in args.netuids:
        metagraph = subtensor.metagraph(netuid=netuid)
        pos_emission = sum(1 for v in metagraph.emission if float(v) > 0)
        pos_incentive = sum(1 for v in metagraph.incentive if float(v) > 0)
        top_emission = max(float(v) for v in metagraph.emission) if len(metagraph.emission) else 0.0
        rows.append(
            {
                "netuid": netuid,
                "miners_with_positive_emission": pos_emission,
                "miners_with_positive_incentive": pos_incentive,
                "top_emission": top_emission,
            }
        )

    output = {
        "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "network": args.network,
        "rows": rows,
    }
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
