## Context

Lido em 2026-12-15 no commit `722d826`. `SKILL.md`: trilho 2 "Never merge. Never close the issue directly", descrição com "for merging
PRs" (1016 dos 1024 caracteres permitidos), passo 14 fechando em "next human step (review/merge)". `board-sync.md`, *Transitions*: Done
"never set by the skill". `move-card.py`: `TARGETS = ("ready", "in_progress", "review")`, mas `Card.walk` já termina em `("done", "Done")`
e `Card.is_open` já existe. `spec-rite.md`, *Archive is not part of this run*. `execution-flow.md`: "this skill never merges" na tabela
de lotes, e *Until the merge*. O repositório permite squash, merge e rebase, apaga o branch no merge (`delete_branch_on_merge: true`) e
publica versão pelo semantic-release.

## Goals / Non-Goals

**Goals:** a execução só diz "terminado" depois do merge e da conferência; o merge acontece só com o sim da pessoa e com o pull request
limpo; o card chega a Done mesmo com o fluxo do quadro desligado.

**Non-Goals:** auto-merge; merge de pull request que a execução não abriu; deploy; mudar os fluxos do quadro; os pull requests já abertos.

## Decisions

- **D1 — Uma pergunta, duas respostas, no fim do relatório.** É o formato da caixa de próximo passo do app (TR3). A pergunta substitui
  "next human step (review/merge)".
- **D2 — O sim vale para um pull request, nesta sessão.** Nunca herdado de outro item nem de uma resposta anterior. O arquivamento da
  change entra na mesma pergunta, nomeado nela, porque só move a change e sincroniza a spec (precedente: #385).
- **D3 — O merge fica no laço principal e preso ao commit lido.** `gh pr merge <n> --<método> --match-head-commit <sha>`: um push depois
  da leitura faz o merge falhar em vez de levar código não lido. O método é o do repositório: o único permitido, ou o que o histórico usa
  (aqui, squash); na dúvida, pergunta. O cenário "A merge is never in a batch" continua valendo.
- **D4 — Limpo quer dizer três leituras.** `gh pr checks` com saída 0 (8 é pendente, e pendente bloqueia); nenhuma `reviewThreads` com
  `isResolved: false`; `mergeable: MERGEABLE`. Qualquer outra leitura é relatada e o merge não roda.
- **D5 — Filhos empilhados param o merge.** Pull request aberto com base no branch que o merge apaga é nomeado e a execução espera a
  pessoa, em vez de mudar a base de um pull request que ela não abriu.
- **D6 — Done pelo mesmo script.** `--to done` reaproveita a sequência e a recusa de pular coluna; recusa issue aberta. Só sai de In review.
- **D7 — A conferência é a casa nova, em `SKILL.md`, passo 15.** `board-sync.md`, `spec-rite.md` e `split-sets.md` apontam para ela.
- **D8 — A descrição troca palavras, não cresce.** Está a 8 caracteres do limite: o texto novo sai do que já existe.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Quando a execução pode fazer merge e a conferência de fechamento | `execute-backlog` (`SKILL.md`, novo passo 15) | casa nova; `board-sync.md`, `spec-rite.md` e `split-sets.md` apontam para ela |
| Comandos que nunca entram num lote (merge incluído) | `agent-delegation` | já é a casa; `execution-flow.md` aponta para ela |
| Transições do card | `execute-backlog` (`references/board-sync.md`) | já é a casa; ganha a linha Done |
| Momento do arquivamento da change | `execute-backlog` (`references/spec-rite.md`) | já é a casa; muda para depois do merge |

## Risks / Trade-offs

- [Merge que a pessoa não quis] → sim por pull request, nesta sessão, nunca inferido.
- [O classificador de permissões nega o merge] → relatar e dar o comando; nunca contornar.
- [`--delete-branch` na base de um pull request empilhado fecha o filho] → D5: a execução nomeia o filho e espera a pessoa, sem mudar a base dele.
- [Release falho escondido] → a conferência lê o release e não diz "terminado" sem ele.
- [Worktree] → o branch padrão pode estar aberto em outra árvore; a conferência atualiza com `git fetch` e `pull --ff-only` onde ele está
  aberto e limpo, e senão diz que não atualizou.

## Decided at plan approval (2026-12-15)

- D2 confirmado: um sim cobre os dois merges, o do pull request e o do pull request de arquivamento, e a pergunta diz isso por extenso.
- D5 confirmado: com um pull request filho empilhado, a execução para e espera; a base do filho não é mudada.
- `README.md` entra no escopo: as duas linhas que dizem que a skill nunca faz merge.
