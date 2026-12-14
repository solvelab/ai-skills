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
- **D4 — Atraso da API.** Medido em 2026-12-14 no quadro temporário 19: em 3 gravações a API mostrou o valor novo na primeira leitura depois do `updatedAt` da view, cerca de 4 s depois (consulta a cada ~1,5 s). A nota "the API may lag a few seconds" continua ao lado de ordem e agrupamento, pedindo para perguntar de novo.
  salvar exige a tela.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Como é o quadro padrão | `backlog` (`references/board-standard.json`) | já é a casa |
| Limites da API e passos de tela | `backlog` (`references/gh-projects.md`) | já é a casa |
| Leitura da configuração | `execute-backlog` (`references/move-card.py`) | não muda |

## Risks / Trade-offs

- [Quadros que passam hoje passam a ter um desvio] -> é *different*, e o relatório diz onde clicar.
- [A API atrasa depois de salvar a ordem] -> medido em 3 gravações, menos de 5 s; a nota de atraso fica.
- [Salvar a view na tela exige dois cliques: **Save view** e o **Save** do diálogo *Save display options*] -> escrito em `gh-projects.md` e em `board-standard.json`; sem o segundo clique nada é gravado e a página parece certa. Causa possível das duas views da #346, não provada.
