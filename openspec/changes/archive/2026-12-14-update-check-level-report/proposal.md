# Change: O relatório do nível nomeia os itens da lista pelo título

## Why

Os níveis de verificação (#352) foram observados em seis execuções reais (#356). Em todas, o relatório dizia o nível, a razão e o que ficou de
fora. Os itens da lista do `bug-hunter` apareciam com nomes que variam de uma execução para outra: *Shape* e *Concurrency* no lugar de
*Shape, not just size* e *Concurrency at burst, not in pairs*, *Idempotency* e *Idempotency / replay*, e *Score*, que é uma camada e não um
item. A tabela *Depth by check level* usa a forma curta, a lista usa o título inteiro, e "título" não está definido em nenhum dos dois.

## What Changes

- `bug-hunter`: *Depth by check level* usa os títulos inteiros da lista e diz o que é um título: o início em negrito do item, escrito por inteiro.
- `execute-backlog`: a linha *Check level* do plano, a matriz de validação e o passo 14 dizem "pelo título", apontando para o `bug-hunter`.
- `skills-catalog`: o requisito "Backlog execution skill" diz que os itens aplicados são nomeados pelo título.
- `research/check-levels/`: o registro datado da observação, com o método da medição de tempo e o script que o refaz (`--selftest`).

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: o requisito "Backlog execution skill" ganha uma frase e muda um cenário.

## Impact

- Skills `execute-backlog` (`SKILL.md`, `references/validation-matrix.md`, `references/execution-flow.md`) e `bug-hunter`, com as cópias geradas.
- `research/check-levels/`, fora de `skills/`: nada disso é publicado aos consumidores.
- Nenhuma skill entra, sai ou muda de nome. Nenhuma chave de configuração.
