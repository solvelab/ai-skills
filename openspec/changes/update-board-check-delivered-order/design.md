## Context

Lido em 2026-12-13 no commit `7695d6c`. A API devolveu `Closed DESC` e nenhum agrupamento para Delivered no AI-SKILLS (3). `check-board.py` já
compara `sort` e `group` de qualquer view que os declare; Delivered não os declarava.

## Goals / Non-Goals

**Goals:** uma ordem errada em Delivered aparece no relatório; quem cria um quadro do modelo chega ao padrão só com a skill.

**Non-Goals:** Type nas views, limite de coluna e soma de Estimate (a API não devolve); apagar views por script; copiar um quadro por script.

## Decisions

- **D1 — A ordem entra como dado, com `by_hand`.** O padrão continua sendo a única descrição. `by_hand` diz ao `--apply` que a ordem é só
  conferida: o REST recusa Closed na criação, então tentar aplicá-la quebraria a criação da view.
- **D2 — O agrupamento vazio também é comparado** (`group: []`). Uma view que ainda agrupa por Status, como a "Team items" original, é *different*.
- **D3 — O desvio vai para a tela, nunca vira mudança.** `sort` e `grouping` já estão em `BY_HAND` em `check-board.py`; o `--apply` converge sem
  tentar corrigi-los.
- **D4 — Atraso da API.** A nota "the API may lag" continua ao lado de ordem e agrupamento. O atraso entre salvar e a API mostrar não foi medido:
  salvar exige a tela.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Como é o quadro padrão | `backlog` (`references/board-standard.json`) | já é a casa |
| Limites da API e passos de tela | `backlog` (`references/gh-projects.md`) | já é a casa |
| Leitura da configuração | `execute-backlog` (`references/move-card.py`) | não muda |

## Risks / Trade-offs

- [Quadros que passam hoje passam a ter um desvio] -> é *different*, e o relatório diz onde clicar.
- [A API atrasa depois de salvar a ordem] -> a nota de atraso fica; o atraso não foi medido.
