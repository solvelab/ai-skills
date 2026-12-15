# Change: Estado permitido na conferência de fechamento não impede o "terminado"

## Why

A #389 exercitou os caminhos de merge e fechamento da #387. No caminho "eu reviso", a pessoa fez o merge sem apagar o branch, e a
conferência de fechamento leu tudo certo, mas terminou com "o item só fica completo depois desses dois passos": tratou como linha fora do
lugar o branch remoto mantido e a `main` local não atualizada, dois estados que o passo 15 permite. Como a skill nunca apaga branch, um
merge feito pela pessoa sem apagar o branch deixaria o item sem "terminado" para sempre. O Diego aprovou a correção em 2026-12-15.

## What Changes

- `execute-backlog`, passo 15: um estado que a conferência permite — o branch remoto mantido, ou o branch padrão local não atualizado, com
  o motivo — conta como linha no lugar, é citado com o comando que o resolve e não impede o "terminado". A skill continua sem apagar branch.
- Requisito *An execution ends at the merge*: a mesma regra e um cenário do branch mantido.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: o requisito "An execution ends at the merge" ganha a regra do estado permitido e um cenário.

## Impact

- Skill `execute-backlog`: `SKILL.md` (parágrafo final do passo 15 e versão) e as cópias geradas por `generate.sh`.
- Nenhuma skill entra, sai ou muda de nome.
