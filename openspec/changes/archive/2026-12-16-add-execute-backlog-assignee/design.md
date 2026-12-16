## Context

Lido em 2026-12-16 no commit `2493a24`. `execute-backlog/SKILL.md`: o passo 3 já para em bloqueador aberto com o card onde está; o passo 8
move para In progress; o passo 13 abre o PR; os passos 14 e 15 escrevem comentário, relatório e conferência de fechamento. Nenhum lê ou
grava assignee. `backlog/references/backlog-config.md` já declara `assignees: []` ("optional default assignees"), mas nenhum comando da
skill `backlog` o aplica (`grep -rn -- "--assignee" skills/backlog` vazio). O repositório não tem `CODEOWNERS`.

## Goals / Non-Goals

**Goals:** o quadro responde "quem está nisso" a partir de In progress; item de outra pessoa para antes de qualquer trabalho; o relatório
nomeia cada papel, lido do GitHub.

**Non-Goals:** atribuir outras pessoas; pedir revisores fora do `CODEOWNERS`; chave nova de config; preencher itens já abertos ou
fechados; mudar as views do quadro; registrar a IA como autora.

## Decisions

- **D1 — Quem executa é a conta do `gh`.** `@me` no comando; o login lido (`gh api user --jq .login`) é o que se compara e o que aparece
  na linha de papéis, para que uma conta compartilhada fique visível.
- **D2 — Atribuição é sinal, não portão.** Falha ao atribuir é informada e a execução segue; só a atribuição de outra pessoa para, no
  passo 3, antes de mexer no card.
- **D3 — Assumir troca o assignee.** "take it over" é `--remove-assignee <login> --add-assignee "@me"`; "work alongside" só acrescenta.
- **D4 — Parte de um conjunto.** Atribui-se a parte executada; o pai não, porque cada parte pode ter outra pessoa.
- **D5 — Revisores.** A execução não pede revisor; lê `reviewRequests` do PR, que o GitHub preenche a partir do `CODEOWNERS`.
- **D6 — Linha de papéis.** Formato `Roles: created by @a · assigned to @b · pull request by @c · reviewers requested: none`, cada valor
  de `gh issue view --json author,assignees` e `gh pr view --json author,assignees,reviewRequests`; após o merge, `· merged by @d` de
  `gh pr view --json mergedBy`.
- **D7 — backlog.** Assignee vazio por padrão; `--assignee` só com `assignees` da config ou login nomeado pela pessoa. A prévia diz
  "empty: execute-backlog assigns whoever runs it".

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Atribuir o item a quem executa, linha de papéis | `execute-backlog` (`SKILL.md`, passos 3, 8, 13–15) | new, canonical here |
| Comando da atribuição ao lado da ida para In progress | `execute-backlog` (`references/board-sync.md`) | link para o passo 8 |
| Assignee na criação do item | `backlog` (`SKILL.md` passo 9, `issue-template.md` *Field guidance*, `gh-projects.md`) | aponta para o `execute-backlog` que preenche |

## Risks / Trade-offs

- [Conta do `gh` não é a pessoa no teclado] → a linha de papéis mostra o login.
- [Sem permissão para atribuir] → informado; a execução segue.
- [Atribuição velha de execução abandonada] → a parada pergunta; "take it over" troca.
- [`reviewRequests` esvazia quando a revisão é enviada] → a linha diz revisores *pedidos* no momento da leitura.

## Open questions

- Nenhuma em aberto além da aprovação do plano.
