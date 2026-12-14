# Run `make help` to see the commands.
SHELL := /bin/bash
-include .env
export

help:            ## list commands
	@grep -E '^[a-z-]+:.*##' Makefile | sed 's/:.*##/\t/'

setup:           ## create .venv and install Python packages
	python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

models:          ## download the local LLM and embedding model (one time, ~5.5 GB)
	ollama pull $(LLM_MODEL) && ollama pull $(EMBED_MODEL)

up:              ## start local AWS (Floci)
	docker compose up -d

down:            ## stop local AWS
	docker compose down

check:           ## confirm Floci and Ollama are working
	.venv/bin/python scripts/check_env.py

hello-rag:       ## run the 60-line RAG example
	.venv/bin/python scripts/hello_rag.py

TF := $(shell command -v terraform || echo $(HOME)/.local/bin/terraform)

tf-init:         ## install Terraform if needed, then init infra/
	bash scripts/install-terraform.sh && $(TF) -chdir=infra init

tf-apply:        ## create the infrastructure on Floci
	$(TF) -chdir=infra apply

infra-list:      ## show buckets, vector buckets and indexes on Floci
	.venv/bin/python scripts/list_infra.py

test:            ## run the unit tests
	.venv/bin/python -m pytest -q

ingest:          ## store a folder of documents: make ingest DIR=data/sample/acme TENANT=acme
	.venv/bin/python -m rag.ingest $(DIR) $(TENANT)
