## Context

Lido em 2026-12-15 no commit `76da28f`. `SKILL.md`, passo 15: "the remote branch is gone, or named as left, never deleted here; the local
default branch brought up to date with `git pull --ff-only` where it is checked out and clean, or the line says it was not", e depois
"Only when every line is in place does the report say the item is finished and the session can be archived. A line out of place is named,
with what fixes it." A simulação do caminho 3 da #389 (comentário 7735150337) leu os dois estados permitidos como fora do lugar.

## Goals / Non-Goals

**Goals:** o texto diz que os estados permitidos estão no lugar; o "terminado" sai quando só eles restam.

**Non-Goals:** apagar branch pela skill; mudar o que a conferência lê; mudar o merge.

## Decisions

- **D1 — Estado permitido é linha no lugar.** Citado com o comando que o resolve (`git push origin --delete <branch>`, ou
  `git checkout <default> && git pull --ff-only`), sem impedir o "terminado".
- **D2 — A skill nunca apaga branch.** Fica como está; a pessoa decide.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando a conferência de fechamento deixa dizer "terminado" | `execute-backlog` (`SKILL.md`, passo 15) | already canonical; as referências só apontam para o passo 15 |

## Risks / Trade-offs

- [Branch esquecido no remoto] → a linha nomeia o branch e o comando que o apaga; a decisão é da pessoa.

## Decided at plan approval (2026-12-15)

- O Diego aprovou: o estado permitido conta como linha no lugar, citado com o comando que o resolve, e a skill nunca apaga branch.
