# Change: O detector de prosa mede Markdown sem quebra de linha

## Why

O teste da #332 com um card real mostrou que a conferência de idioma não media nada. O detector toma por minificado todo arquivo com
uma linha acima de 400 caracteres e pula o arquivo inteiro. Corpo de issue é escrito sem quebra dentro do parágrafo, então esse é o
caso comum. A sessão leu `findings: 0` como "nada apontado".

## What Changes

- `code-locale`: `check-prose-locale.py` deixa de aplicar a exclusão de minificado a Markdown. Em código-fonte ela continua.
- `backlog`: rodada que não mediu nenhum trecho conta como "não medido", e não como limpa.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog item creation skill" e "Code locale has a canonical home".

## Impact

- Skills afetadas: `code-locale` e `backlog`. Nenhuma entra, sai ou muda de nome.
- Repositório com `.code-locale` passa a receber avisos em Markdown que antes era pulado. Markdown só avisa, então nada passa a reprovar.
