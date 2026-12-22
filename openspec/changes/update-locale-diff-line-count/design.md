## Context

Lido em 2026-12-22 sobre `1ca8bab`. Nas duas funções `scan_diff`, toda linha que não começa com `-` avança o contador. A
nota do git começa com uma barra invertida e entra nessa conta.

O Stop gate corta o texto do diff com `splitlines()`, que quebra também numa quebra de página. O resto de uma linha cortada
chega sem o sinal do diff e é contado de propósito, porque `new_version` divide o arquivo do mesmo jeito (#433).

## Goals / Non-Goals

**Goals:** os mesmos achados, nas linhas certas, com ou sem quebra de linha no fim da versão antiga ou da nova.

**Non-Goals:** as regras de nome e de prosa, e a contagem de linhas cortadas numa quebra de página.

## Decisions

- **D1 — Comparar com o texto inteiro da nota.** Ignorar tudo o que começa com barra invertida, ou com barra e espaço,
  deixaria de contar o resto de uma linha cortada que comece assim, e desfaria o que a #433 garante. Medido: com
  `q = 1`, uma quebra de página, `\ rest` e um identificador na linha seguinte, a comparação exata mantém o achado na
  linha 6, e a comparação por barra e espaço o leva para a 5. O git não traduz a nota: na versão 2.47.3 o texto é fixo
  em `xdiff/xutils.c`.
- **D2 — Um nome só, no detector de identificadores.** O detector de prosa já importa o irmão pelo caminho e lê dele as
  tabelas comuns. A constante `NO_NEWLINE_NOTE` segue essa regra, sem cópia.
- **D3 — No detector de prosa a nota também não entra na sequência de linhas.** Uma linha de contexto entra em branco para
  separar dois comentários. A nota não é uma linha do arquivo e não separa nada.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Idioma do identificador e da prosa | `code-locale` | already canonical |

## Risks / Trade-offs

- Um diff feito pelo `diff -u` do GNU em outro idioma traz a nota traduzida, e ela continua contada como hoje. Os
  detectores documentam só a leitura de `git diff`.
