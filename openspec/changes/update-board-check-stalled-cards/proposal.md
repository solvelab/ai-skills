# Change: Avisar dos cards parados e mostrar em Delivered só o que foi entregue

## Why

A conferência do quadro olha como ele é montado (colunas, campos, views, automações) e não diz nada sobre os cards. Trabalho que parou no meio
e issue fechada na coluna errada não aparecem em lugar nenhum. A view Delivered mostra tudo o que está em Done, e por isso também o que foi
cancelado ou marcado como duplicado: em 2026-12-14 são 30 cards assim nos onze quadros que estão no padrão. Issue: #375.

## What Changes

- `backlog`: `check-board.py` lista os cards abertos há mais de 7 dias em *In progress* ou *In review* e as issues fechadas fora de *Done*. As duas
  contagens ficam na segunda linha do relatório. Nada disso tira o quadro do padrão nem muda o código de saída.
- `backlog`: `board-standard.json` ganha o limite de dias (`stalled_after_days`), o filtro novo de Delivered (`status:{done} reason:completed`) e a
  descrição da Delivered que o padrão anterior deixou.
- `backlog`: o `--apply` corrige no lugar a Delivered do padrão anterior, gravando só o filtro. Uma view mudada por uma pessoa continua como está.
- `backlog`: a prévia de um item novo mostra uma linha com as duas contagens, só quando há o que dizer.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: três requisitos alterados, com cenários novos: "Backlog item creation skill", "The backlog board standard is data and can be
  checked" e "A board can be brought to the standard". O terceiro não estava na issue: o texto dele manda manter como está toda view que não seja a
  original do GitHub, o que contradiz a correção no lugar que a issue pede.

## Impact

- Skill afetada: `backlog`. Nenhuma entra, sai ou muda de nome. `execute-backlog` não muda.
- Todo quadro que está no padrão passa a ter um desvio *different* (nunca *broken*) até o filtro de Delivered ser corrigido. São onze hoje, um deles o
  modelo dos quadros novos. A correção de cada um depende da aprovação do mantenedor.
- Uma leitura a mais por conferência, de 1 ponto da cota do GitHub.
