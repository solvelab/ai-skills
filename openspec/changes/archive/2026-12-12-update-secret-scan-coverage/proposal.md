# Change: O scan-secrets lê todo arquivo do repositório e não imprime o valor achado

## Why

O gate promete falhar com credencial em "any tracked text file", mas só lê uma lista de sufixos (issue #259). Um token em
`.rs`, `.html`, `.env` ou num arquivo sem sufixo passa com `no credentials found`. Quando acha, imprime o valor, e o
segredo vai para o log do CI. E `Logitech BRIO 1.0.85.0` reprova o build por parecer um IPv4 público.

## What Changes

- A árvore é o que o git lista: rastreados e não rastreados que o `.gitignore` não exclui. Só arquivo binário fica fora, e
  a saída conta quantos. O histórico deixa de filtrar por sufixo.
- A saída traz arquivo, linha e classe, nunca o valor.
- IPv4 público passa a detalhe operacional, como o privado: é reportado e não reprova.
- Arquivo que não pôde ser lido, ou pasta que não é repositório, sai com código 2 em vez de aprovar.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-authoring`: "The catalog carries no credentials" passa a dizer o que é lido, o que é impresso e o que não
  reprova.

## Impact

- Skills afetadas: nenhuma. Composição do catálogo inalterada.
- Quem pina o scanner por sha256 só recebe a mudança ao re-pinar. Um repositório com segredo num arquivo antes ignorado
  passa a reprovar, e um IPv4 público deixa de reprovar.
