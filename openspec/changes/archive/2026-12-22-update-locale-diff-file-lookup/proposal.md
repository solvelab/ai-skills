# Change: O --diff abre o arquivo certo a partir de uma subpasta

## Why

No `--diff`, o detector de identificadores abre o arquivo do diff para saber se a linha está dentro de um comentário
(issue #433). Ele procura primeiro na pasta atual e para no primeiro arquivo que existe. Numa subpasta que tem um arquivo
com o mesmo caminho relativo, ele abre o arquivo errado. O resultado muda com a pasta: uma frase correta em português
vira achado, ou um identificador em português deixa de ser acusado.

## What Changes

- O `check-identifier-locale.py` procura o arquivo primeiro na raiz do repositório, depois na pasta atual e nas pastas
  acima dela.
- Um arquivo que não tem o que o diff mostra não encerra a busca: o detector passa para a próxima pasta.
- Quando dois arquivos têm as linhas adicionadas nos mesmos números, decide o identificador da versão nova, que o git
  escreve na linha `index` do diff. É isso que mantém correta a leitura de um diff feito com `git diff --relative`.
- O KNOWN LIMIT 7 diz o caso que continua ambíguo.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Code locale has a canonical home" ganha a regra de que a pasta de execução não muda o resultado.

## Impact

- Skills afetadas: `code-locale` (patch). Composição do catálogo inalterada.
- Nenhuma opção, saída ou código de saída do detector muda.
- Os hooks de sessão carregam o detector pelo caminho e não mudam. O Stop gate já informa a raiz do repositório.
- Quem pina o detector recebe a correção ao re-pinar.
