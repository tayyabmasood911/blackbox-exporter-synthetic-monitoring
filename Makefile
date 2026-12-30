SHELL := /usr/bin/env bash

.PHONY: help validate lint test up down clean

help:
	@echo "Available commands:"
	@echo "  make validate  - Validate YAML, alert rules, dashboard JSON, and k8s manifests"
	@echo "  make lint      - Run Python and shell syntax checks"
	@echo "  make test      - Execute automated test suite"
	@echo "  make up        - Start local Blackbox Exporter + Prometheus stack"
	@echo "  make down      - Stop local stack"
	@echo "  make clean     - Clean temporary Python cache files"

validate:
	python3 -c "import glob, json, yaml; yfiles = ['config.yml', 'blackbox.yml', 'dns_probe.yml', 'prometheus.yml', 'alert.rules.yml', 'docker-compose.yml', '.github/workflows/ci.yml'] + glob.glob('k8s/*.yaml'); [list(yaml.safe_load_all(open(f))) for f in yfiles]; jfiles = glob.glob('grafana/**/*.json', recursive=True); [json.load(open(f)) for f in jfiles]; print(f'Validated {len(yfiles)} YAML and {len(jfiles)} JSON files.')"

lint:
	python3 -m py_compile tests/test_validation.py
	bash -n scripts/healthcheck.sh

test:
	python3 -m pytest -v

up:
	docker compose up -d

down:
	docker compose down

clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} +
