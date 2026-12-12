# Change: O --diff sabe se a linha adicionada está dentro de uma docstring

## Why

No `--diff`, uma linha acrescentada no meio de uma docstring cuja abertura fica acima do hunk é lida como código (issue
#267). A prosa em português vira achado `non-ascii`, e o Stop gate e o CI barram um texto correto. O KNOWN LIMIT 7
afirmava o contrário, que esse caso só deixava de acusar.

## What Changes

- O `check-identifier-locale.py` lê o arquivo na árvore de trabalho para saber o estado do bloco, e só reporta as linhas
  adicionadas.
- Se a árvore não tem a versão que o diff descreve, vale a leitura de antes, só com as linhas adicionadas.
- Um `locale-ok` que já estava no arquivo passa a valer para a linha acrescentada abaixo dele.
- O Stop gate informa ao check a raiz do repositório medido.
- O KNOWN LIMIT 7 diz o que pode errar, nos dois sentidos.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Code locale has a canonical home" ganha o caso da linha dentro de um bloco aberto fora do hunk.

## Impact

- Skills afetadas: `code-locale` (patch). Composição do catálogo inalterada.
- Quem pina o detector recebe a correção ao re-pinar.
