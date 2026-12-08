# Roteiro — 30 dias até a viagem

**Regra principal: um passo por dia já conta como dia ganho.** Dois passos é bônus. Cada passo leva de 25 a 50 minutos e tem um "pronto quando" — quando chegar lá, marque `[x]`, faça um commit e pare se quiser.

Outras regras:
- Escolha o passo do dia na noite anterior. De manhã é só abrir e começar.
- Travou por mais de 20 minutos? Cole o erro no Claude. Travar sozinho por uma hora é o que faz desistir.
- Celular em outro cômodo durante o passo.
- O resto do dia segue o plano: 1 hora de inglês e as candidaturas.

---

## Semana 1 (01–07/12) — Ambiente e o primeiro RAG

- [x] **1. Docker no WSL2.** Instale o Docker Desktop com a integração WSL ligada (Settings → Resources → WSL integration). Se já tiver, pule.
  *Pronto quando:* no terminal do Ubuntu (WSL), `docker run hello-world` imprime a mensagem de boas-vindas.

- [x] **2. Ollama com a sua GPU.** No Ubuntu do WSL: `curl -fsSL https://ollama.com/install.sh | sh`. Depois `nvidia-smi` deve mostrar a RTX 4070. Dentro da pasta do projeto: `cp .env.example .env` e `make models` (baixa ~5,5 GB).
  *Pronto quando:* `ollama list` mostra `qwen3:8b` e `nomic-embed-text`.

- [x] **3. Tudo verde.** `make setup`, `make up`, `make check`.
  *Pronto quando:* as cinco linhas terminam em OK. **Este é o primeiro marco — comemore.**

- [x] **4. Entender o RAG.** Rode `make hello-rag`, leia `scripts/hello_rag.py` (60 linhas) e teste outras perguntas: `make hello-rag Q="How much is the home-office allowance?"`. Faça uma pergunta que os documentos não respondem e veja o que acontece.
  *Pronto quando:* você consegue explicar **em inglês, em voz alta**, os 4 passos do RAG (vale gravar e contar como o treino de inglês do dia).

- [x] **5. Ver o retrieval errar.** Troque a lista `DOCS` por 6 a 10 parágrafos de uma documentação que você conhece (AWS, Trino, Iceberg). Faça perguntas difíceis.
  *Pronto quando:* você anotou em `docs/notes.md` pelo menos um caso em que o documento errado veio em primeiro e por que você acha que isso aconteceu.

## Semana 2 (08–14/12) — Ingestão na "AWS" local

- [ ] **6. Terraform no Floci.** Em `infra/`, configure o provider AWS apontando para `http://localhost:4566` e crie o bucket `rag-docs`. Se o provider tiver os recursos de S3 Vectors, crie também o vector bucket e o índice (dimensão 768, distância cosine); se não tiver, crie por script.
  *Pronto quando:* `terraform apply` cria tudo e `aws s3 ls` mostra o bucket.

- [ ] **7. Chunking.** Função que lê `.md`/`.txt` e divide em pedaços de ~800 caracteres com 100 de sobreposição, mais testes com `pytest`.
  *Pronto quando:* os testes passam.

- [ ] **8. Ingestão.** Script: sobe o arquivo no S3 → gera chunks → embeddings no Ollama → `put_vectors` no S3 Vectors, com metadados `tenant`, `source` e `chunk_id`.
  *Pronto quando:* uma pasta com 5 documentos vira vetores e `list_vectors` mostra todos.

- [ ] **9. Busca.** Embedding da pergunta → `query_vectors` com top-k e filtro por `tenant`.
  *Pronto quando:* a busca devolve os chunks certos para 3 perguntas de teste.

- [ ] **10. RAG completo.** Junte a busca do passo 9 com a resposta do `hello_rag.py`.
  *Pronto quando:* você pergunta e recebe a resposta com as fontes citadas. **Segundo marco.**

## Semana 3 (15–21/12) — A API

- [ ] **11. FastAPI.** Rotas `/health`, `/ingest` (upload de arquivo) e `/ask`.
  *Pronto quando:* dá para usar tudo pela página `/docs` do FastAPI.

- [ ] **12. Streaming.** `/ask` devolve a resposta em streaming (Server-Sent Events).
  *Pronto quando:* a resposta aparece aos poucos no `curl -N`.

- [ ] **13. Multi-tenant.** Header `X-Tenant-Id` obrigatório; a busca filtra por tenant.
  *Pronto quando:* um teste prova que o tenant A não enxerga documentos do tenant B.

- [ ] **14. Avaliação.** 10 perguntas com o documento esperado; um script mede quantas vezes o documento certo veio no top-3.
  *Pronto quando:* você tem um número (ex.: 8/10) e uma ideia para melhorá-lo.

- [ ] **15. Container.** `Dockerfile` da API e a API no `docker-compose.yml` junto com o Floci.
  *Pronto quando:* `docker compose up` sobe tudo e o `/ask` funciona.

## Semana 4 (22–29/12) — Plataforma e vitrine

- [ ] **16. CI.** GitHub Actions rodando lint, testes e build da imagem a cada push.
  *Pronto quando:* o selo do workflow fica verde no README.

- [ ] **17. Kubernetes.** Helm chart simples da API; deploy num cluster local (EKS do Floci, que roda k3s, ou `kind`).
  *Pronto quando:* `kubectl port-forward` e o `/ask` respondem pelo cluster.

- [ ] **18. Pronto para o Bedrock.** Uma interface de "provider" com duas implementações: Ollama (local) e Bedrock (AWS), escolhida por variável de ambiente. Não precisa gastar nada: o Bedrock do Floci responde com respostas fictícias, o que basta para testar a integração.
  *Pronto quando:* trocar `LLM_PROVIDER=bedrock` muda o caminho sem mudar o código da API.

- [ ] **19. README de portfólio.** Diagrama de arquitetura, decisões e trade-offs, como rodar, quanto custaria na AWS real.
  *Pronto quando:* alguém que nunca viu o projeto consegue rodá-lo só lendo o README.

- [ ] **20. Publicar.** Repositório público, link no site e no currículo, post no LinkedIn em inglês contando o que você aprendeu.
  *Pronto quando:* o post está no ar. **Marco final antes da viagem.**

24 e 25/12 são folga. Sobrou dia? Use para repetir o passo que ficou mais fraco, não para começar coisa nova.
