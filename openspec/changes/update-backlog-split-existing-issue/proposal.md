# Change: Manter a issue existente como pai quando ela é dividida em duas

## Why

As duas skills dão ordens opostas desde a 3.18.0. O `backlog` só cria pai para três ou mais partes, e duas usam apenas o link de bloqueio. O
`execute-backlog` manda dividir um item grande demais com ele mesmo como pai, mesmo em duas partes. Quando vale a primeira regra, a issue
original fica aberta com o escopo inteiro, e ninguém confere os seus critérios nem a fecha.

## What Changes

- `backlog`: uma issue que já existe e é dividida passa a ser o pai das partes, mesmo de duas. Ela não é criada de novo, e o seu texto não é
  editado.
- Uma ideia nova que vira dois itens continua sem pai, só com o link de bloqueio quando um espera o outro.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog item creation skill" passa a separar a divisão de uma ideia nova da divisão de uma issue que já existe.

## Impact

- Skill `backlog`: `SKILL.md`, passos 8 e 10, e as cópias geradas.
- `execute-backlog` não muda: `references/split-sets.md` já diz a regra certa.
