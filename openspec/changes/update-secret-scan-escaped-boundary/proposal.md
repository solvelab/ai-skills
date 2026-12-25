# Change: O scan-secrets acusa a chave que vem logo depois de uma quebra de linha escapada

## Why

Num `.env` numa linha só, ou num texto JSON, a quebra de linha aparece como dois caracteres, `\` e `n`. A letra do escape
encosta na primeira letra da chave, a fronteira de palavra (`\b`) não existe e nada é acusado: o CI passa com uma chave na
árvore (issue #457).

## What Changes

- O texto é lido como está e, quando tem quebra de linha ou tabulação escapada, também com cada uma trocada por espaços. Um
  lugar só, `ESCAPED_BREAK`, diz quais escapes contam. Vale para todas as classes: as oito da issue, mais
  `generic assigned secret`, `connection string w/ creds` e os dois IPv4, que tinham a mesma causa.
- Contam `\n`, `\t`, `\r` e a forma hexadecimal dos mesmos três caracteres (`\x0a`, `\u000a` e pares).
- O `--selftest` cobre cada classe depois de cada escape, e a execução real do script com saída 1, arquivo, linha e classe.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-authoring`: o requisito `The catalog carries no credentials` passa a dizer o que conta como começo de uma credencial.

## Impact

- Skills afetadas: nenhuma. Composição do catálogo inalterada.
- Quem pina o scanner recebe a mudança ao re-pinar, e pode passar a falhar por uma chave que já estava lá: é o que a issue pede.
