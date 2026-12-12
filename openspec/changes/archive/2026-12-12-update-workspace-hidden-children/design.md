## Context

Lido em 2026-12-12 no commit `a6e244e`. O #261 registrou o risco e deixou a decisão para o dono.

## Goals / Non-Goals

**Goals:** os dois hooks e a skill concordam sobre quem é filho de um workspace.

**Non-Goals:** ler `workspace.repos` do `backlog.yml`; mais de um nível de workspace.

## Decisions

- **D1 — O critério é o nome começar com `.`**, sem lista de ferramentas conhecidas.
- **D2 — Vale só para filho.** Quem abre a sessão dentro de um repositório oculto está trabalhando nele.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| O que é um workspace | `backlog` | already canonical |

## Risks / Trade-offs

- Um repositório de verdade com nome oculto deixa de ser visto da raiz → continua visto de dentro, e o KNOWN LIMIT diz.
