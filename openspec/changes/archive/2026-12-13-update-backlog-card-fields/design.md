## Context

Lido em 2026-12-13 no commit `c7ca701`. O `gh` 2.106.0 cria a issue com `--type`, `--parent`, `--blocked-by` e `--blocking`, e
devolve `issueType`, `parent`, `blockedBy` e `subIssues` em `gh issue view --json`. A organização tem os tipos Task, Bug e Feature
ativos. Uma conta pessoal responde 404 para `orgs/<login>/issue-types`.

## Goals / Non-Goals

**Goals:** quem abre o quadro sabe o que é o item, se está bloqueado e de que conjunto faz parte, sem ler o corpo.

**Non-Goals:** preencher issues antigas, organizar as visões do quadro (#328), datas, milestone e o campo Effort.

## Decisions

- **D1 — Os bloqueios saem de uma consulta separada no `move-card.py`.** Se ela falhar, o card anda e a saída diz que os bloqueios não
  foram lidos. Alternativa descartada: pôr o campo na consulta do card, porque um servidor sem esse campo derrubaria a movimentação
  inteira e também o hook `board-rite.py`, que usa a mesma consulta.
- **D2 — O script avisa, a skill para.** A decisão de seguir com um item bloqueado é da pessoa, e o código de saída continua falando só
  do quadro.
- **D3 — A parada vem antes de mover para Ready.** Um item bloqueado não está pronto, e o card fica onde estava.
- **D4 — O tipo vem da organização, sem chave de configuração.** A lista é lida na hora. Uma chave nova repetiria o que o GitHub já
  responde.
- **D5 — O item pai é criado primeiro, e as partes em ordem de dependência.** Cada `gh issue create` já leva o pai e os bloqueios, sem
  uma segunda passada.
- **D6 — O item pai não leva Size nem Estimate.** A soma das partes contaria duas vezes.
- **D7 — Os critérios de aceite ficam fora do bloco recolhido.** São lidos por quem aprova e marcados na execução.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Card inteiro: tipo, pai, bloqueios e conferência | `backlog` | mora aqui |
| Nome das seções por idioma | `backlog` (`references/issue-template.md`) | mora aqui |
| Idioma do item | `backlog` (*Language of the item*) | já canônico; a tabela de nomes aponta para ela |
| O que acontece com um item bloqueado | `execute-backlog` | mora aqui |
| Sequência das colunas | `move-card.py` | já canônico, sem mudança |

## Risks / Trade-offs

- A automação do quadro pode adicionar a sub-issue antes da skill → conferir que `gh project item-add` devolve o mesmo card.
- Um bloco recolhido esconde texto de quem lê rápido → só entra nele o que é técnico.
- Uma consulta a mais por movimento → só para Ready e In progress.

## Open Questions

- O ícone "Blocked" no quadro é da interface do GitHub: a API confirma a ligação, e a pessoa confirma o ícone.
