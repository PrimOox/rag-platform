# RAG Platform on AWS (local-first)

A multi-tenant Retrieval-Augmented Generation platform designed for AWS — S3, S3 Vectors, EKS and Amazon Bedrock — that runs entirely on a laptop at zero cloud cost.

- **Local AWS:** [Floci](https://github.com/floci-io/floci), an open-source AWS emulator, serves S3, S3 Vectors and EKS on `localhost:4566`.
- **Local models:** [Ollama](https://ollama.com) runs the LLM (`qwen3:8b`) and the embedding model (`nomic-embed-text`) on the GPU.
- **Same code in the cloud:** the AWS SDK only needs a different endpoint, and the model provider switches from Ollama to Bedrock by configuration.

> Work in progress — built step by step. See the roadmap in `ROTEIRO.md`.

## Run it

Requirements: Docker, Python 3.11+, Ollama, an NVIDIA GPU with 8 GB+ of VRAM (or patience on CPU).

```bash
cp .env.example .env
make setup      # Python virtualenv and packages
make models     # download the models (one time)
make up         # start local AWS
make check      # every line should say OK
make hello-rag  # the smallest possible RAG, explained in 60 lines
```

## Architecture

_Diagram coming with the ingestion pipeline (step 10)._

## Why local-first

Developing against an emulator keeps the feedback loop fast and the bill at zero; the design targets real AWS services so it can be deployed with Terraform when needed.
