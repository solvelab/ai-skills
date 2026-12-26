# Change: O `devils-advocate` também questiona decisões e operações, antes que aconteçam

## Why

O protocolo lista quatro momentos: rascunho, plano, resultado e análise pedida como profunda. Uma recomendação que
define um projeto e uma operação num sistema em uso ficam de fora, e em 2026-12-26 um serviço em uso mudou de versão e de
número de instâncias sem ninguém questionar. Além disso, uma sessão aberta antes da atualização do plugin não oferece o
agente, e o protocolo só manda seguir sem ele. A issue #469 pede as duas coisas.

## What Changes

- `skills/execute-backlog/references/devils-advocate.md`: momentos `decision` e `operation`, com o que conta, o que não
  conta e um exemplo de cada lado; o que a proposta de uma operação precisa ter; a regra permanente da pessoa ou do projeto,
  que pode somar momentos; e o leitor substituto, que recebe o arquivo do agente quando a sessão não o oferece.
- `execute-backlog` e `backlog`: apontam para a regra permanente onde hoje o trabalho pequeno fica de fora.
- `claude/global/personal-rules.md`: a regra que dispara os dois momentos fora do rito.
- `docs/en/SETUP.md`: quando o agente é chamado.
- `research/devils-advocate/`: a prova com duas operações e duas decisões, e a decisão sobre um agente especializado.

## Capabilities

### Modified Capabilities

- `skills-catalog`: MODIFIED **The backlog rite has each delivery of some size questioned**; ADDED **A decision that is
  expensive to undo and an operation on a system in use are questioned before they happen**.

## Deliberately not done

- Mudar o texto do agente: ele foi medido como está.
- Chamar por padrão em item `XS` e em mudança `local`: nenhuma falha desse tipo foi registrada.
- Criar um agente especializado: só vira proposta se a prova reprovar.
- Hook ou checagem que bloqueie: o agente aconselha.

## Impact

- Affected specs: `skills-catalog`.
- Affected skills: `backlog` e `execute-backlog`, com versão nova. O catálogo continua com a mesma composição.
- Affected code: só as cópias geradas em `plugins/` e `cursor/`.
