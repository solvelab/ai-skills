## Context

Lido em 2026-12-13 no commit `745259e`. A regra do pai está no passo 8 de `skills/backlog/SKILL.md` e no requisito "Backlog item creation skill".
`references/split-decision.md` decide quantos itens existem e remete os links ao `SKILL.md`.

## Goals / Non-Goals

**Goals:** as duas skills dizem a mesma coisa sobre dividir uma issue que já existe.

**Non-Goals:** dar pai a uma ideia nova que vira dois itens; editar o texto da issue original; mudar como um conjunto é executado.

## Decisions

- **D1 — O que decide é a issue já existir, não o número de partes.** Ela guarda o escopo e os critérios do todo. Sem o link, eles ficam soltos.
- **D2 — O pai existente não é criado nem editado.** O modelo *Parent item* serve só para um pai novo. O passo 10 cria apenas as partes.
- **D3 — O bloqueio entre as partes não muda.** Com ou sem pai, uma parte que espera a outra leva o link.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Links de uma divisão | `backlog` (`SKILL.md`, passo 8) | já é a casa |
| Quando um item vira vários | `backlog` (`references/split-decision.md`) | não muda; já remete os links ao `SKILL.md` |
| Item que se mostrou grande demais | `execute-backlog` (`references/split-sets.md`) | não muda; já pede a issue como pai |

## Risks / Trade-offs

- [A issue original traz critérios que nenhuma parte cobre] → são conferidos na execução da última parte, regra que já existe em `split-sets.md`.
