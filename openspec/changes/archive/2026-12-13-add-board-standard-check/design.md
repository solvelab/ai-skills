## Context

Lido em 2026-12-13 no commit `7e56fa9`. Quatro quadros reais foram lidos pela API: AI-SKILLS (3), Tools (5), code-drivers (7) e Bisclip (12).
A issue fala em nove quadros abertos; hoje são dez.

## Goals / Non-Goals

**Goals:** em um comando, saber se o quadro está no padrão, o que difere e o que a diferença causa.

**Non-Goals:** alterar um quadro (#345); bloquear a criação de uma issue; avaliar o conteúdo dos cards.

## Decisions

- **D1 — O padrão é um arquivo JSON, separado do script.** A #345 vai aplicar o mesmo arquivo. Uma segunda descrição do padrão envelheceria.
- **D2 — O script importa o `move-card.py`.** Configuração, precedência e chamada ao `gh` já têm uma casa, e o hook do quadro já faz essa
  importação. As duas skills viajam no mesmo plugin. Instalada sozinha, a `backlog` responde "não conferido" e diz o que falta.
- **D3 — Dois níveis.** *Broken*: falta uma coluna, um campo ou uma automação da qual as skills ou os movimentos dependem. *Different*: só
  afeta a leitura, como view, descrição, README, ordem das colunas e opções de Size.
- **D4 — A saída segue o `move-card.py`:** 0 no padrão, 1 fora, 2 uso errado, 3 não conferido. "Não conferido" nunca vira aprovação.
- **D5 — Sobra não é desvio.** View, campo, automação e campo visível a mais são ignorados. Uma coluna a mais é *different*: o
  `move-card.py` não sabe mover um card que esteja nela.
- **D6 — Nomes vêm da configuração.** `columns`, `defaults.status` e `fields` trocam o nome esperado, inclusive dentro dos filtros das views.
- **D7 — O que a API não mostra é listado como "conferir no olho".** Além dos quatro itens da issue, entram dois medidos agora: as opções de
  Priority, que voltam vazias quando o campo é da organização, e o agrupamento de Delivered, que a API ainda mostra como Status depois de
  a tela ter sido mudada (#328).
- **D8 — Filtro é comparado pelo significado.** Maiúsculas, espaços e a ordem dos termos e dos valores não contam como diferença.
- **D9 — Uma consulta serve para organização e usuário**, por `repositoryOwner`. Uma lista cortada pela paginação vira "não conferido".
- **D10 — `board_standard: off` desliga o aviso.** Sem a chave, a conferência roda. Um quadro passado em `--board` é conferido mesmo assim,
  porque a pessoa pediu.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Como é o quadro padrão | `backlog` (`references/board-standard.json`) | mora aqui, novo |
| Leitura e precedência da configuração | `execute-backlog` (`references/move-card.py`), contrato em `backlog` (`references/backlog-config.md`) | já canônico; o script importa |
| Sequência das colunas | `execute-backlog` (`references/move-card.py`) | já canônico; os nomes padrão são importados |
| Campos e opções de um card | `backlog` (`references/gh-projects.md`) | já canônico, sem mudança |

## Risks / Trade-offs

- Pessoas de fora usam a skill com outro quadro → só avisa, e a chave desliga.
- O padrão e o quadro de referência se afastam → a validação desta mudança roda o script no quadro AI-SKILLS.
- A API pode atrasar em relação à tela na ordem e no agrupamento → o relatório diz isso ao lado desses desvios.

## Open Questions

Nenhuma.
