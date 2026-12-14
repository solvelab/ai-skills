# Change: Conferir a ordem da view Delivered e documentar o modelo de quadro

## Why

A conferência pede que uma pessoa olhe a ordem e o agrupamento de Delivered, mas a API passou a devolver os dois: em 2026-12-13 ela mostrou
`Closed DESC` e nenhum agrupamento nos onze quadros. Hoje uma ordem errada passa como "no padrão", e já aconteceu no próprio AI-SKILLS (#346).
Além disso, nada na skill diz que um quadro criado do modelo chega sem descrição e sem README, nem como abrir uma view com as opções já postas
pelo endereço e conferir o que foi salvo. Issue: #353.

## What Changes

- `backlog`: `board-standard.json` ganha a ordem de Delivered (`Closed DESC`, sem agrupamento), marcada como `by_hand`, e perde o item
  correspondente da lista "conferir no olho".
- `backlog`: `check-board.py` compara a ordem e o agrupamento de Delivered, nunca tenta aplicar a ordem (o REST recusa Closed na criação) e
  avisa, na lista de `--apply`, que a view criada precisa dela na tela. O autoteste cobre a ordem certa, outra ordem e o agrupamento.
- `backlog`: `gh-projects.md` corrige a tabela de limites, e ganha os passos do modelo e as opções de uma view pelo endereço.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito "The backlog board standard is data and can be checked" alterado, com dois cenários novos.

## Impact

- Skill afetada: `backlog`. Nenhuma entra, sai ou muda de nome. `execute-backlog` não muda.
- Quadros abertos que hoje passam podem passar a ter um desvio *different* (nunca *broken*), com o lugar onde clicar.
- Nenhum quadro existente é alterado.
