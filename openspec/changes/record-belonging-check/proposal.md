# Change: Registrar a conferência feita antes do pull request

## Why

A regra dos achados (#361) manda conferir, antes do pull request, que nada que pertence à issue ficou de fora. Ela não manda escrever que a
conferência foi feita. Na #294, primeira execução observada com a regra, os achados incluídos apareceram e a conferência não: quem lê o
relatório não sabe se ela aconteceu. A #376 pede que o relatório a mostre.

## What Changes

- `execute-backlog`: depois da conferência, uma linha no pull request e no relatório final diz quantos achados pertencem, quantos foram
  resolvidos e quantos a pessoa separou ou deixou de fora. A linha sai também quando nenhum pertence.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Findings of an execution have a destination" passa a exigir essa linha, com dois cenários novos.

## Impact

- Skill `execute-backlog`: `SKILL.md`, `references/execution-flow.md` e `references/acceptance-tracking.md`, e as cópias geradas.
- Nenhuma skill entra, sai ou muda de nome.
