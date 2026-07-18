#!/usr/bin/env python3
"""Validate research or live-miner environment variables without reading keys."""

from __future__ import annotations

import argparse
import os


LIVE_REQUIRED = (
    "SUBTENSOR_NETWORK",
    "BT_WALLET_PATH",
    "WALLET_NAME",
    "WALLET_HOTKEY",
    "NETUID",
)
FORBIDDEN_SECRET_ENV = (
    "MNEMONIC",
    "SEED_PHRASE",
    "SECRET_PHRASE",
    "COLDKEY_PRIVATE_KEY",
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("research", "live"),
        default="research",
        help="Research mode needs no wallet variables.",
    )
    parser.add_argument(
        "--requires-public-axon",
        action="store_true",
        help="Require AXON_PORT only when the audited subnet needs a public axon.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    forbidden = [key for key in FORBIDDEN_SECRET_ENV if os.getenv(key)]
    if forbidden:
        print("Unsafe secret variables detected. Keep seed material out of miner environments:")
        for key in forbidden:
            print(f"- {key}")
        return 2

    if args.mode == "research":
        print("Research mode ready. Wallet variables are not required.")
        return 0

    required = list(LIVE_REQUIRED)
    if args.requires_public_axon:
        required.append("AXON_PORT")
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        print("Missing live-miner environment variables:")
        for key in missing:
            print(f"- {key}")
        return 1

    print("Live-miner environment names are present.")
    print("This check does not authorize registration or prove subnet eligibility.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
