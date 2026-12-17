# Change: A leitura do passo 2 do execute-backlog vira uma chamada de script que nenhum modelo pula

## Why

O passo 2 do `execute-backlog` pede a consulta dos vínculos nativos (bloqueadores, pai, partes) e a leitura de quem tem o item e de qual é
a conta da sessão, em prosa com um bloco de código. Nada confere que rodou. Medido em 2026-12-16 em três execuções de
`/execute-backlog 1` no Sonnet (`claude -p`, `gh` falso que registra as chamadas), antes da mudança: a consulta de vínculos rodou antes
do card sair de Backlog em 2 de 3, o login e os assignees em 2 de 3, e a leitura completa em 1 de 3. O bloqueador aberto ainda era lido
pelo guarda do `move-card.py`, mas depois do portão do passo 3. O pai e as partes não eram lidos: numa parte de um conjunto, a execução
planejaria a parte como item avulso (#400).

## What Changes

- `references/move-card.py` ganha `--read`: uma chamada `gh api graphql` e uma `gh api user`, uma resposta JSON com `open_blockers`,
  `hidden_blockers`, `parent`, `parts`, `assignees` e `login`. Leitura que falha vira `null` e entra em `not_read`.
- `execute-backlog`, passo 2: a consulta e os comandos de assignee e login saem do texto; o passo chama o script, antes de o card mexer,
  e cita o JSON. O passo 3 decide sobre essa saída, como já decidia.
- `--selftest` cobre item com pai, com bloqueador aberto, atribuído a outro login, sem vínculos, consulta que falha e login que falha.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito "Backlog execution skill" — a leitura de vínculos, assignees e login é uma chamada do script da skill.

## Impact

- Skill `execute-backlog`: `SKILL.md` (passo 2, cabeçalho de verificação e versão) e `references/move-card.py`, mais as cópias geradas por
  `generate.sh`.
- Nenhuma skill entra, sai ou muda de nome. O que o passo 3 decide não muda.
