## Context

Lido em 2026-12-12 sobre a branch da #262, que mexe no mesmo arquivo.

## Goals / Non-Goals

**Goals:** o `--diff` e o modo arquivo concordam sobre o que é prosa nas linhas adicionadas.

**Non-Goals:** o detector de prosa, que declara o mesmo limite no próprio cabeçalho e, nesse caso, deixa de medir em vez
de acusar errado.

## Decisions

- **D1 — Ler o arquivo, não adivinhar pelo hunk.** No meio de uma docstring longa o hunk não traz nenhum delimitador, e
  `\"\"\"` abre e fecha com o mesmo texto. Pedir mais contexto ao git só empurraria o limite e mudaria a receita que os
  repositórios já colaram.
- **D2 — Conferir antes de confiar.** Toda linha adicionada tem que estar no arquivo, no próprio número. Um arquivo
  editado depois do `git add` ou um diff lido em outro checkout não passa nessa conferência.
- **D3 — Só as linhas adicionadas são medidas.** As outras são lidas apenas quando podem abrir ou fechar um bloco. Um
  arquivo de 100 mil linhas com uma linha mudada custa 0,2 s, contra 0,08 s.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Idioma do identificador | `code-locale` | already canonical |

## Risks / Trade-offs

- O check passa a ler arquivos no modo `--diff` → só caminhos do diff, sem seguir link simbólico.
