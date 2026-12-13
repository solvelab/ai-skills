# Change: O backlog decide quando uma ideia vira vários itens

## Why

A skill `backlog` sabe publicar uma divisão (pai, sub-issues, ordem de criação), mas não diz quando dividir. A decisão fica a cargo de
cada execução, e a prévia não mostra que a pergunta foi feita. Os 20 itens L e XL já entregues neste repositório saíram cada um em um
único PR. Issue: #340.

## What Changes

- `backlog`: passo novo entre as perguntas e a triagem do rito. Ele lista os resultados que a ideia pede e decide quantos itens ela vira.
- `backlog`: referência nova, `references/split-decision.md`, com os critérios, a ordem e exemplos resolvidos.
- `backlog`: toda prévia diz quantos itens e por quê. Uma divisão abre com a sequência: ordem, título, o que entrega, o que espera,
  tamanho e o que pode andar em paralelo.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog item creation skill".

## Impact

- Skill afetada: `backlog`. Nenhuma entra, sai ou muda de nome.
- Como a divisão é publicada não muda. Executar uma ideia dividida é a #341.
