# Prerequisites

## Offline Starter

The local demo requires:

- macOS or Linux.
- Python 3.10 or newer.
- Git.
- A terminal.

It does not require:

- A Bittensor wallet.
- TAO.
- A GPU.
- Docker.
- A public IP.
- An API key.

## Install

```bash
python3 --version
git --version

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e .

bts-miner doctor
bts-miner demo
```

Windows mining is not supported by current official Bittensor guidance. WSL
can be useful for learning, but production mining support remains
subnet-specific.

## BTCLI Is a Separate Layer

BTCLI is optional for the offline demo and required for live chain inspection.
Current official guidance supports BTCLI with Python 3.9-3.12. If the starter
runs on a newer Python version, create a separate Python 3.12 environment for
BTCLI instead of forcing incompatible packages into one environment.

Official installation options include:

```bash
pip install bittensor-cli
```

or, on macOS:

```bash
brew install btcli
```

Verify the installed command:

```bash
btcli --version
btcli subnets --help
```

Use only official installation sources.

## Conditional Requirements

Install or purchase these only after the official miner and validator audit:

- Docker or another container runtime.
- Public IPv4/IPv6 endpoint and port forwarding.
- Continuous server uptime.
- LLM, search, scraping, indexing, storage, or data APIs.
- Large datasets or persistent disk.
- CPU-heavy native tools.
- Dedicated or rented GPU.
- External account, account age, creator, KYC, or contribution eligibility.

The requirement must be linked to current official code or documentation.
