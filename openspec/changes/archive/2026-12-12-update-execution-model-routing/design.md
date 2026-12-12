## Context

Lido em 2026-12-12 no commit `8d5a442`. O `execute-backlog` só cita subagente para leitura (passo 5). `agent-delegation` manda
quem chama escrever o arquivo, salvo quando escrever no contexto isolado é o próprio trabalho comprado.

Na ferramenta de agente do Claude Code, o parâmetro `model` da chamada vence o da definição, inclusive `inherit`, e aceita só
apelido de modelo. O parâmetro `effort` pede a versão 2.1.292 ou mais nova. Um agente sem esforço declarado, num modelo
diferente do da conversa, não herda o esforço dela.

## Goals / Non-Goals

**Goals:** tirar a implementação da conversa principal, no modelo mais barato adequado a cada parte, com a mesma conferência.

**Non-Goals:** trocar o modelo da conversa; hook que obrigue a informar o modelo; partes ou issues em paralelo; outros
fornecedores.

## Decisions

- **D1 — A distribuição liga por configuração.** O critério da issue diz que o padrão não muda se a qualidade cair ou o custo
  subir, e isso ainda não foi medido. Publicar ligado mudaria o padrão antes da prova.
- **D2 — A regra fala em degrau; o nome do modelo fica na ligação.** Os nomes vencem em semanas, a dificuldade não.
- **D3 — O teto é um degrau.** Parte classificada acima do teto não é rebaixada em silêncio: o plano mostra o conflito e o
  usuário decide.
- **D4 — A issue pequena feita na conversa só vale se o modelo da conversa for o de algum degrau.** Com a conversa num modelo
  acima do teto, até a issue pequena vira uma parte. Sem isso, duas regras da issue se contradizem: a pequena feita na
  conversa e o modelo de planejamento que não implementa.
- **D5 — Um agente escreve por vez.** Os agentes dividem a mesma árvore de trabalho, e paralelismo está fora do escopo.
- **D6 — Primeira reprovação volta para o mesmo agente; a segunda sobe um degrau, num agente novo.** O novo recebe o que foi
  tentado e a saída da falha. Reprovada no teto, a execução para.
- **D7 — `opusplan` não serve.** Ele troca o modelo da conversa entre planejar e executar, o que recomeça o cache a cada troca, e
  executa tudo num modelo só, sem olhar a dificuldade da parte.
- **D8 — O script de medição fica em `research/`.** A especificação manda a prova ficar fora do que é publicado. O relatório da
  execução usa os tokens que a ferramenta de agente informa, e diz quando ela não informa.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Degraus, subida de degrau e quando a implementação pode ser delegada | `agent-delegation` | already canonical; a seção de degraus cresce |
| Onde os degraus entram no fluxo da issue | `execute-backlog` | link para `agent-delegation`; só o despacho fica aqui |
| Seção *Execution profile* e chave `execution` | `backlog` | o formato mora aqui; o critério é um link |
| Nome de modelo por degrau | `claude/global/personal-rules.md` | ligação local; link para `agent-delegation` |
| Conferir pela evidência, e não pelo relato | `verify-before-claiming` | link |

## Risks / Trade-offs

- O agente barato erra e a correção sai mais cara → conferência obrigatória, subida de degrau e custo medido com as correções.
- A conversa relê tudo para conferir e anula o ganho → ela lê o diff e a saída das validações, e não a árvore inteira.
- O modelo esquece de informar o modelo do agente → a medição conta as chamadas sem modelo. Um hook só entra se isso aparecer.

## Open Questions

- O ganho real. Só 3 execuções reais respondem, e elas acontecem depois desta mudança.
- O peso de cada modelo no limite da assinatura. A documentação lida não informa; a medição usa preço de tabela da API.
