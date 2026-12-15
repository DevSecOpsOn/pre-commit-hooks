SKILL_ROOT := ../..
REPO_ROOT := $(abspath $(SKILL_ROOT)/../..)
export REPO_HOST_PATH := $(REPO_ROOT)
REPAIR_ENV_FILE ?= /Users/rodrigocarvalho/.gemini/config/skills/orunassa-agent-swarm/assets/repair-runtime/.env
export REPAIR_ENV_FILE
COMPOSE := docker compose -p pre-commit-hooks-repair -f docker-compose.yml
IMAGE := orunassa-repair:1.18.2
HOST_PLATFORM := $(shell uname -s):$(shell uname -m)
ifeq ($(HOST_PLATFORM),Linux:x86_64)
TARGET ?= full
else ifeq ($(HOST_PLATFORM),Linux:amd64)
TARGET ?= full
else
TARGET ?= runtime
endif

.PHONY: bootstrap build up down test verify local-repair check-openhands
bootstrap:
	python3 bootstrap.py
build:
	@if [ "$(TARGET)" = full ] && [ "$(HOST_PLATFORM)" != Linux:x86_64 ] && [ "$(HOST_PLATFORM)" != Linux:amd64 ]; then \
		echo "ERROR: full requires Linux x86-64; omit TARGET for automatic selection or use TARGET=runtime" >&2; exit 1; \
	fi
	docker build -f Dockerfile --target $(TARGET) -t $(IMAGE) $(SKILL_ROOT)
up:
	$(COMPOSE) up -d repaird
check-openhands:
	$(COMPOSE) exec -T repaird python -c 'import os,urllib.request; urllib.request.urlopen(os.environ["OPENHANDS_SERVER_URL"].rstrip("/")+"/health", timeout=5)'
down:
	$(COMPOSE) down
test:
	python3 -m unittest discover -s tests -v
verify:
	$(COMPOSE) --profile cli run --rm repair-cli cli detect --repo /source
local-repair:
	$(COMPOSE) --profile cli run --rm repair-cli cli run --repo /source
