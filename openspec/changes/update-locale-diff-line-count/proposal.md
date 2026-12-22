# Change: A nota de falta de quebra de linha no fim não conta como linha

## Why

Quando a versão antiga de um arquivo não tem quebra de linha no fim, o git escreve a nota `\ No newline at end of file` no
meio do diff (issue #442). Os dois detectores de idioma contam essa nota como linha do arquivo, e tudo o que foi
adicionado depois dela sai com o número um acima do certo.

No detector de identificadores o erro muda também a resposta. Com o número errado, ele não reconhece o arquivo e lê só as
linhas adicionadas: uma frase correta em português numa docstring vira achado, e um identificador em português abaixo dela
passa.

## What Changes

- `check-identifier-locale.py` e `check-prose-locale.py` deixam de contar a nota no modo `--diff`.
- Só o texto exato que o git escreve é ignorado. Uma linha do arquivo com esse mesmo texto continua contada, porque no
  diff ela vem depois de um espaço ou de um sinal de mais.
- O `--selftest` de cada detector ganha os casos com a nota.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Code locale has a canonical home" ganha a regra do número da linha e o cenário da quebra de linha.

## Impact

- Skills afetadas: `code-locale` (patch). Composição do catálogo inalterada.
- Nenhuma opção, texto de saída ou código de saída dos detectores muda.
- Os hooks de sessão carregam os detectores pelo caminho e recebem a correção sem edição.
- Quem pina o detector recebe a correção ao re-pinar.
