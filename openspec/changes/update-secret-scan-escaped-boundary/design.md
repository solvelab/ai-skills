## Context

Lido em 2026-12-25 no commit `eb6ff33`. `PATTERNS`, em `scripts/scan-secrets.py`, tem 13 classes; 12 começam com `\b`, e só
`private key block` não.

## Goals / Non-Goals

**Goals:** acusar a chave depois de uma quebra de linha ou tabulação escapada, como já se acusa depois da real.

**Non-Goals:** classe nova de credencial; atualizar os repositórios que pinam o scanner.

## Decisions

- **D1 — Ler o texto duas vezes, em vez de alargar a fronteira dos padrões.** A segunda leitura troca cada escape por espaços do
  mesmo tamanho, então a linha do achado não muda. Ela só acrescenta: tudo o que a primeira leitura acha continua achado. Um
  candidato que atravessa a quebra é descartado, porque uma credencial não tem quebra de linha no meio.
- **D2 — O que foi tentado antes e descartado.** Pôr o escape na fronteira de cada padrão achava as chaves, mas uma connection string
  vai até o primeiro `@` e só para em espaço: `redis://example…\nB=postgres://…@` virava um candidato só, e a palavra `example`
  calava a senha real. Recomeçar a busca dentro do candidato descartado resolvia isso, mas tornava a leitura quadrática e
  acusava texto sem credencial.
- **D3 — `\x0a`, `\x0d`, `\x09` e as formas `\u000a`, `\u000d`, `\u0009` entram.** São a mesma quebra escrita de outro jeito, e o
  custo medido em falso positivo foi zero (tarefa E.2). Também conta a barra dobrada (`\\n`), que é a quebra num JSON dentro de
  outro.
- **D4 — O resto fica fora, escrito no KNOWN LIMIT do script.** Octal (`\012`), `\f`, `\v`, `\b`, `\0`, cor de terminal
  (`\x1b[0m`), `%0A`, a crase do PowerShell e os escapes de pontuação (`\u0022`) não são a quebra de linha que a issue pede.
- **D5 — O segredo com aspas escapadas (`password = \"…\"`) fica fora.** Também não é visto depois de um espaço: a causa são as
  aspas, não a quebra de linha. Fica escrito no KNOWN LIMIT.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Gate de credenciais | capability `skills-authoring` | already canonical |

## Risks / Trade-offs

- A segunda leitura acusa o que não é chave → casos silenciosos no selftest e contagem em código de terceiros (E.2).
- Num caminho do Windows, `C:\tsk-…` com vinte caracteres seguidos é acusado: `\t` seguido de `sk-`. O mesmo com a barra dobrada. Aceito; um gate de
  credencial erra para o lado de acusar.
- Um arquivo com escape é lido duas vezes → perto do dobro do tempo nele; o tempo do conjunto está em E.2.
- Uma connection string que a primeira leitura junta com a seguinte conta como duas ocorrências → só o número muda; arquivo, linha
  e saída estão certos.
