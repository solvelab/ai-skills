## Context

Lido em 2026-12-13 no commit `081008d`. Em 47 issues públicas e da organização com dependências, a contagem aberta do resumo nunca foi menor
que os bloqueios abertos visíveis. Três tinham bloqueio aberto oculto, e numa delas a lista mostrava só um bloqueio fechado.

## Goals / Non-Goals

**Goals:** um item com bloqueio aberto que não aparece nunca passa por livre sem aviso.

**Non-Goals:** dizer qual é a issue oculta, porque o GitHub não diz; impedir o card de andar; mudar a consulta de um conjunto dividido.

## Decisions

- **D1 — A conta é a mesma de `split-sets.md`:** abertos no resumo menos abertos que foram lidos. `hidden_blockers` acima de zero é aviso.
  Cobre de uma vez o bloqueio invisível e o aberto além dos 50 primeiros.
- **D2 — Só o resumo decide.** Um bloqueio fechado que não aparece não impede nada e não é dito. A comparação antiga, do total com o que foi
  lido, sai: o total nunca conta o que a conta não vê. No esquema do GitHub o resumo não pode vir nulo, e uma resposta sem ele é dita como
  não lida por inteiro.
- **D3 — O passo 2 troca `gh issue view` por uma consulta GraphQL.** O `gh issue view` não devolve o resumo de dependências. A consulta traz
  também o pai e o número de partes, e continua sendo um comando só.
- **D4 — Bloqueio aberto oculto para e pergunta, como um visível.** Antes, "lido em parte" deixava a execução seguir.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Leitura dos bloqueios antes do plano | `execute-backlog` (`SKILL.md`, passos 2 e 3) | já é a casa |
| Aviso ao mover o card | `execute-backlog` (`references/move-card.py`) | já é a casa; `references/board-sync.md` só descreve |
| Bloqueio oculto num conjunto dividido | `execute-backlog` (`references/split-sets.md`) | não muda |

## Risks / Trade-offs

- [Um servidor sem o campo recusa a consulta inteira] → a saída diz que os bloqueios não foram lidos, nunca que não há nenhum.
- [O resumo atrasa em relação à lista] → menor que os abertos visíveis, não gera aviso, e os visíveis continuam listados.
