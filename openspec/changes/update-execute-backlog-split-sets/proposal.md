# Change: Executar uma ideia dividida, parte por parte

## Why

O `backlog` já divide uma ideia em partes ligadas a um item pai (#340), e o `execute-backlog` não sabe o que é um pai. Com o número dele,
a execução não encontra requisitos nem regra do que fazer: a pessoa abre o quadro, lê as ligações e descobre sozinha a próxima parte. No
único conjunto já entregue neste repositório, o #343, o card do pai ficou em Backlog até o dia em que foi fechado, e o fechamento foi à mão.

## What Changes

- `execute-backlog`: reconhece um pai, mostra as partes com o estado de cada uma e propõe a próxima que está livre. Uma parte por execução.
- `execute-backlog`: o card do pai acompanha a primeira parte que começa, sem nunca passar à frente dela.
- `execute-backlog`: na última parte, confere os critérios do pai. Só com todos provados o pull request fecha também o pai.
- `execute-backlog`: um item que se mostra grande demais para na análise, antes do plano, e a pessoa escolhe entre seguir inteiro e dividir.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito novo, "A split set is executed part by part". "Backlog execution skill" não muda: o conjunto é um caminho à
  parte, e uma issue sem partes e sem pai segue como hoje.

## Impact

- Skill: `execute-backlog` (`SKILL.md`, `references/split-sets.md`, que é nova, `references/board-sync.md` e
  `references/acceptance-tracking.md`), README e as cópias geradas.
- Nenhuma skill entra, sai ou muda de nome. Nenhum script e nenhuma chave de configuração novos.
