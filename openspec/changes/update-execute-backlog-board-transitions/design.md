## Context

Lido em `f8f9769` (topo de `origin/master`) em 2026-12-12.

- `skills/execute-backlog/SKILL.md` — passo 3 termina em "Gate passed → move the board item to the
  ready column"; passo 7 termina em "Move the board item to the configured in-progress column".
- `skills/execute-backlog/references/board-sync.md` — tabela de transições e a receita com
  `gh project item-list` mais `gh project item-edit`.
- `claude/global/hooks/locale-rite.py` — precedente de hook que nega em `PreToolUse`, importa por
  caminho o script da skill dona da doutrina e tem saída por variável de ambiente.
- `openspec/specs/skills-catalog/spec.md`, "The development rite is enforced outside the model's
  discretion" — aquele artefato informa e nunca nega. Esta change não o altera: cria outro.

Uma consulta GraphQL a partir da issue devolve item, project, campo Status, opções e valor atual.
Isso dispensa `item-list`, que atrasa logo após `item-add` (`skills/backlog/references/gh-projects.md`).

## Goals / Non-Goals

**Goals:**

- Toda issue executada passa por Ready antes do plano e por In progress antes do branch.
- O salto é recusado por um mecanismo, e a recusa diz o comando que resolve.

**Non-Goals:**

- Corrigir o histórico de cards encerrados; mover para Done; mudar colunas ou config dos boards.
- Obrigar um tempo mínimo em Ready.

## Decisions

- **D1 — Ready vem depois do completeness gate, não ao localizar a issue.** O gate é a primeira coisa
  que acontece, então o card anda em segundos; e uma issue incompleta não aparece como pronta.
- **D2 — Script na skill, hook importa o script.** A leitura do card tem uma implementação só. O hook
  acha o script por caminho relativo a si mesmo, como `locale-rite.py` faz com o detector; ausente,
  fica mudo.
- **D3 — O ponto medido é a criação do branch `backlog/<n>-*`.** É o único ato da execução com nome
  determinado pela skill (rail 3) e com o número da issue dentro. Editar arquivo não traz o número.
- **D4 — Só o estado antes de Ready nega.** Ready, In progress e adiante passam. Exigir In progress
  negaria o comando que move o card e cria o branch na mesma linha.
- **D5 — Colunas pelo nome, na ordem do ciclo.** `defaults.status`, `columns.ready`,
  `columns.in_progress`, `columns.review`, com os padrões atuais. Coluna que o board não tem sai da
  sequência; um board sem Ready não é bloqueado.
- **D6 — Saídas do script: 0 movido ou já lá, 1 recusado, 2 uso errado, 3 não deu para determinar.** A
  skill para em 1 e avisa e segue em 3, porque falha de board não derruba a execução.
- **D7 — Só biblioteca padrão.** A config é lida por um leitor do subconjunto que o schema usa
  (blocos por indentação, escalares e lista de mapas); PyYAML não é garantido na máquina do usuário.
- **D8 — Issue resolvida por `workspace.issues_repo`, depois `repo`, depois o remoto `origin`.** O
  arquivo de config segue a precedência por arquivo de `backlog-config.md`.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Sequência de colunas do card | `execute-backlog` (`references/board-sync.md`) | already canonical; `SKILL.md` aponta |
| Schema da config do board | `backlog` (`references/backlog-config.md`) | link a partir do script e de `board-sync.md` |
| Regra que precisa de gate vira hook | `agent-delegation` | link; nada restated |
| Nomes em inglês na camada de máquina | `code-locale` | link |

## Risks / Trade-offs

- Branch de repositório secundário leva o número da issue do primário → pode casar com outra issue
  de mesmo número. A negação nomeia título e URL da issue consultada, só considera issue aberta, e a
  dispensa vale para um comando.
- Ready e In progress gravados em sequência passam pelo hook → o passo da skill pede Ready antes do
  plano; o limite fica declarado no docstring.
- Branch com outro nome, criado por script ou pela API escapa → declarado no docstring.
- O hook vem da árvore de trabalho e a skill vem do plugin → a negação traz o caminho absoluto do
  script ao lado do hook, então funciona com a skill em versão anterior.
- Uma chamada de rede por criação de branch `backlog/<n>-*` (0,7 a 0,8 s medidos, hook inteiro), com timeout
  abaixo do limite da fiação.
