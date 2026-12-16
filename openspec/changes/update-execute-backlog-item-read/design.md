## Context

Lido em 2026-12-16 no commit `58cbfe1`. `execute-backlog/SKILL.md` passo 2 traz a consulta GraphQL dos vínculos, `gh issue view --json
assignees` e `gh api user`; o passo 3 decide sobre bloqueadores e assignee. `references/move-card.py` já resolve a issue, tem
`BLOCKERS_QUERY` (guarda ao mover para ready e in_progress) e `--selftest`. O `claude/global/hooks/board-rite.py` importa `read_card` do
mesmo arquivo.

## Goals / Non-Goals

**Goals:** a leitura do passo 2 é um comando só, com uma saída que o passo cita; uma falha de leitura nunca parece vazio.

**Non-Goals:** mudar o que o passo 3 decide; a consulta do `split-sets.md`, que devolve a prioridade das partes; outros passos que o
modelo pode pular; execuções em Opus ou Fable.

## Decisions

- **D1 — Estende o `move-card.py`.** Já resolve a issue a partir da config e já lê bloqueadores; um arquivo novo repetiria a resolução.
- **D2 — `--read` não move nada.** Mesma porta de entrada, ação exclusiva com `--to`.
- **D3 — Uma consulta e um `gh api user`.** Assignees entram na consulta dos vínculos (`assignees(first:20)`), então não há `gh issue view`.
- **D4 — Falha é `null`.** A chave não lida fica `null` e na lista `not_read`; `hidden_blockers` fica `null` quando o resumo some.
- **D5 — Só fatos.** O script não decide parar; isso continua sendo o passo 3.
- **D6 — `BLOCKERS_QUERY` fica.** É o guarda de quem usa só `--to`, inclusive o hook.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Leitura dos vínculos, assignees e login antes do portão | `execute-backlog` (`SKILL.md` passo 2, `references/move-card.py`) | already canonical here; o texto da consulta sai do passo |
| O que fazer com bloqueador, pai e assignee | `execute-backlog` (passo 3, `references/split-sets.md`) | sem mudança |

## Risks / Trade-offs

- [Um script que cresce vira segunda skill] → devolve só fatos; as decisões ficam no passo 3.
- [O modelo ainda pode não chamar o comando] → medido antes e depois na simulação; o passo o põe como primeiro comando e manda citar o JSON.
- [A consulta do `--read` diverge da do `split-sets.md`] → a deste só lê o item; a do conjunto continua sendo a única com prioridade.

## Open questions

- Nenhuma em aberto.
