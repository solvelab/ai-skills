## Context

Lido em 2026-12-25 no commit `eb6ff33`. `PATTERNS`, em `scripts/scan-secrets.py`, tem 13 classes; 12 começam com `\b`, e só
`private key block` não.

## Goals / Non-Goals

**Goals:** acusar a chave depois de uma quebra de linha ou tabulação escapada, como já se acusa depois da real.

**Non-Goals:** classe nova de credencial; atualizar os repositórios que pinam o scanner.

## Decisions

- **D1 — Um `START` só, em vez de escapes repetidos em cada padrão.** É a fronteira de palavra ou um escape logo antes. O
  escape é lido por lookbehind, então não entra no valor nem muda a linha do achado.
- **D2 — `\x0a`, `\x0d`, `\x09` e as formas `\u000a`, `\u000d`, `\u0009` entram.** São a mesma quebra de linha escrita de
  outro jeito, e o custo medido em falso positivo foi zero (tarefa E.2). O preço é tempo de leitura.
- **D3 — O resto fica fora, escrito no KNOWN LIMIT do script.** Octal (`\012`), `\f`, `\v`, `\b`, `\0`, cor de terminal
  (`\x1b[0m`), `%0A` e os escapes de pontuação (`\u0022`, `\u0026`) não são a quebra de linha que a issue pede.
- **D4 — Depois de um candidato descartado, a busca recomeça um caractere adiante, não no fim dele.** Uma connection string
  vai até o primeiro `@` e só para em espaço. Com a quebra escapada não há espaço, então `redis://example…\nB=postgres://…@`
  vira um candidato só, e a palavra `example` cala a senha real. Sem isto, alargar a fronteira também perderia achados de hoje:
  o candidato novo, que começa depois do `\n`, engoliria o antigo.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Gate de credenciais | capability `skills-authoring` | already canonical |

## Risks / Trade-offs

- Fronteira mais larga acusa o que não é chave → casos silenciosos no selftest e contagem em código de terceiros.
- Num caminho do Windows, `C:\tsk-…` com vinte caracteres seguidos seria acusado: `\t` seguido de `sk-`. Aceito; um gate de
  credencial erra para o lado de acusar.
