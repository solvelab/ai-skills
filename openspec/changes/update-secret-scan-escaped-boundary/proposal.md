# Change: O scan-secrets acusa a chave que vem logo depois de uma quebra de linha escapada

## Why

Num `.env` numa linha só, ou num texto JSON, a quebra de linha aparece como dois caracteres, `\` e `n`. A letra do escape
encosta na primeira letra da chave, a fronteira de palavra (`\b`) não existe e nada é acusado: o CI passa com uma chave na
árvore (issue #457).

## What Changes

- Um lugar só, `START`, decide o que pode vir antes de uma chave. Todas as classes que começavam com `\b` passam a usá-lo:
  as oito da issue, mais `generic assigned secret`, `connection string w/ creds` e os dois IPv4, que tinham a mesma causa.
- Valem como fronteira `\n`, `\t`, `\r` e a forma hexadecimal dos mesmos três caracteres (`\x0a`, `\u000a` e pares).
- Um candidato que o filtro de placeholder descarta não esconde mais a chave que está dentro dele.
- O `--selftest` cobre cada classe depois de cada escape, e a execução real do script com saída 1, arquivo, linha e classe.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-authoring`: o requisito `The catalog carries no credentials` passa a dizer o que conta como começo de uma credencial.

## Impact

- Skills afetadas: nenhuma. Composição do catálogo inalterada.
- Quem pina o scanner recebe a mudança ao re-pinar, e pode passar a falhar por uma chave que já estava lá: é um achado real.
