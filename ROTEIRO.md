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

## Semana 2 (08–14/12) — Infra na "AWS" local

- [x] **6. Terraform no Floci.** Em `infra/`, configure o provider AWS apontando para `http://localhost:4566` e crie o bucket `rag-docs`. Se o provider tiver os recursos de S3 Vectors, crie também o vector bucket e o índice (dimensão 768, distância cosine); se não tiver, crie por script.
  *Pronto quando:* `terraform apply` cria tudo e `aws s3 ls` mostra o bucket.

## Mudança de rota (14/12): especialização em harness de agentes

O RAG deixa de ser o produto final e vira **a primeira ferramenta de um agente**. O que vem agora é o harness: o loop, as ferramentas, as regras, os traces e os testes em volta do modelo. Agente = modelo + harness.

## Bloco A (15–17/12) — O RAG vira uma ferramenta

- [ ] **7. Chunking.** Função que lê `.md`/`.txt` e divide em pedaços de ~800 caracteres com 100 de sobreposição, mais testes com `pytest`.
  *Pronto quando:* os testes passam.

- [ ] **8. Ingestão.** Script: sobe o arquivo no S3 (`rag-docs`) → gera chunks → embeddings com o prefixo `search_document: ` → `put_vectors` no índice `chunks`, com metadados `tenant`, `source`, `chunk_id` e o próprio texto.
  *Pronto quando:* uma pasta com 5 documentos vira vetores e `list_vectors` mostra todos.

- [ ] **9. A ferramenta `search_docs`.** Uma função `search_docs(query, tenant, k=4)`: embedding com `search_query: ` → `query_vectors` filtrando por tenant → devolve texto, fonte e nota. Descarta resultados abaixo de uma nota mínima (lição do passo 5: o retrieval sempre devolve *alguma coisa*).
  *Pronto quando:* 3 perguntas de teste trazem os chunks certos e uma pergunta fora do assunto não traz nada.

## Bloco B (18–23/12) — O harness

- [ ] **10. O loop do agente.** `agent/loop.py`: manda a pergunta e a lista de ferramentas para o `qwen3:8b` (tool calling do Ollama); se o modelo pedir uma ferramenta, executa, devolve o resultado e repete; para na resposta final ou em 5 voltas.
  *Pronto quando:* uma pergunta sobre os documentos faz o modelo chamar `search_docs` sozinho, e "quanto é 2+2?" não chama nada.

- [ ] **11. Trace de cada execução.** Cada execução grava um JSON em `runs/`: pergunta, cada chamada de ferramenta com argumentos e resultado, tempo de cada passo e resposta final.
  *Pronto quando:* você abre um arquivo de `runs/` e entende tudo o que o agente fez, sem rodar de novo.

- [ ] **12. Mais ferramentas.** `list_sources(tenant)` e `read_document(source, tenant)`. O que importa aqui é a descrição de cada ferramenta: é o único "manual" que o modelo lê.
  *Pronto quando:* numa pergunta que exige o documento inteiro, o agente encadeia `search_docs` → `read_document` sozinho.

- [ ] **13. Hooks e permissões.** Um hook roda *antes* de cada chamada (bloqueia ferramenta não permitida, tenant diferente do usuário, mais de N chamadas) e outro *depois* (corta resultados grandes demais para o contexto).
  *Pronto quando:* um teste prova que o agente do tenant A não consegue ler documento do tenant B, mesmo se o modelo tentar.

- [ ] **14. Regras e contexto.** Um `AGENTS.md` com as regras do agente, carregado no system prompt; quando o histórico passa de um limite, as mensagens antigas viram um resumo (compaction).
  *Pronto quando:* mudar uma regra no `AGENTS.md` muda o comportamento sem mexer em código.

## Bloco C (26–29/12) — Provar que funciona

- [ ] **15. Evals.** 10 tarefas com o resultado esperado (deve chamar `search_docs`; resposta cita a fonte certa; não inventa quando não sabe). Um script roda todas e dá uma nota. Cada erro que aparecer vira uma regra no `AGENTS.md` ou um hook — a "catraca" do harness.
  *Pronto quando:* você tem uma nota (ex.: 7/10) e uma mudança que a melhorou.

- [ ] **16. MCP.** Exponha `search_docs` como servidor MCP (biblioteca `mcp`, FastMCP). O mesmo servidor serve o seu agente e o Claude Desktop.
  *Pronto quando:* o Claude Desktop consegue pesquisar nos seus documentos pela sua ferramenta.

- [ ] **17. README de portfólio e publicação.** Diagrama (modelo + ferramentas + hooks + traces + evals), as decisões, a nota dos evals e o que melhorou com cada mudança. Post no LinkedIn em inglês contando o que você aprendeu.
  *Pronto quando:* o post está no ar. **Marco final antes da viagem.**

24 e 25/12 são folga. Se não der tempo de tudo, o 16 e o 17 podem ficar para a volta — o 15 não, porque é ele que prova que o harness funciona.

## Depois da viagem

API com FastAPI e streaming, container e Kubernetes, CI no GitHub Actions, gateway de LLM com troca Ollama ↔ Bedrock, traces com OpenTelemetry. Tudo isso vira o "platform" em volta do harness.
