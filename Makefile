.PHONY: help install doctor demo repo-audit assess report test lint audit snapshot

help:
	@echo "Targets:"
	@echo "  make install     Install the local bts-miner command"
	@echo "  make doctor      Check the no-wallet local environment"
	@echo "  make demo        Run the deterministic no-GPU demo"
	@echo "  make repo-audit REPO=https://github.com/owner/repo [NETUID=1]"
	@echo "  make assess      Assess the sanitized example profile"
	@echo "  make report      Render the example decision report"
	@echo "  make test        Run the standard-library test suite"
	@echo "  make lint        Compile Python sources in memory"
	@echo "  make audit       Run tests, links, and public-safety checks"
	@echo "  make snapshot NETUIDS=\"1 2\"   Optional read-only chain snapshot"

install:
	python3 -m pip install -e .

doctor:
	PYTHONPATH=src python3 -m bittensor_mining_starter doctor

demo:
	PYTHONPATH=src python3 -m bittensor_mining_starter demo

repo-audit:
	@test -n "$(REPO)" || (echo 'REPO is required, for example: make repo-audit REPO=https://github.com/owner/repo NETUID=1' && exit 2)
	PYTHONPATH=src python3 -m bittensor_mining_starter repo-audit "$(REPO)" $(if $(NETUID),--netuid "$(NETUID)",)

assess:
	PYTHONPATH=src python3 -m bittensor_mining_starter assess examples/profile.no-gpu-task.example.json

report:
	PYTHONPATH=src python3 -m bittensor_mining_starter report examples/profile.no-gpu-task.example.json

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v

lint:
	python3 scripts/check_python.py

audit: lint test
	python3 scripts/check_links.py
	python3 scripts/check_public_safety.py

snapshot:
	@test -n "$(NETUIDS)" || (echo 'NETUIDS is required, for example: make snapshot NETUIDS="1 2"' && exit 2)
	python3 scripts/subnet_snapshot.py --netuids $(NETUIDS) --network $${SUBTENSOR_NETWORK:-finney}
