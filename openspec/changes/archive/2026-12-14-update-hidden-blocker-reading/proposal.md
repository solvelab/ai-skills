# Change: Avisar sobre um bloqueio que a conta não enxerga

## Why

O GitHub tira da lista de bloqueios os que a conta não pode ver, e também não os conta no total dessa lista. O passo 2 do `execute-backlog` e
o `move-card.py` comparam esses dois números, que por isso sempre concordam: um item com bloqueio aberto e invisível segue como livre, sem
aviso. Lido em 2026-12-13 em `elastic/kibana#309007`: lista vazia, total 0, e o resumo de dependências com 1 bloqueio aberto.

## What Changes

- `execute-backlog`: o passo 2 lê também a contagem aberta do resumo de dependências. Um bloqueio aberto que não aparece é dito como não
  lido, e a execução para e pergunta, com o card onde está.
- `move-card.py`: faz a mesma comparação antes do aviso. O card anda e o código de saída não muda.
- Só com bloqueios fechados, visíveis ou não, nada é dito.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog execution skill" passa a exigir a comparação com o resumo e a pergunta quando há bloqueio aberto oculto.

## Impact

- Skill `execute-backlog`: `SKILL.md`, `references/move-card.py`, `references/board-sync.md` e as cópias geradas.
- `references/split-sets.md` não muda: já lê o resumo desde a 3.18.0.
