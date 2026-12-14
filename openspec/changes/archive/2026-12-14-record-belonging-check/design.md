## Context

Lido em 2026-12-14 no commit `a87af6f`. `acceptance-tracking.md`, em *Gate before the PR*, manda percorrer os achados.
`execution-flow.md`, em *What is recorded*, lista o que vai para o pull request, a issue e o relatório, e não cita essa conferência.

## Goals / Non-Goals

**Goals:** quem lê o pull request ou o relatório vê que a conferência foi feita e o que ela contou.

**Non-Goals:** mudar o destino dos achados, os casos que perguntam ou as listas que já existem; criar um script que confira a linha.

## Decisions

- **D1 — Uma linha com contagem, não uma frase de confirmação.** "Conferido" pode ser escrito sem conferir. Os números têm de bater com a
  seção dos incluídos e com as lacunas, que o leitor vê no mesmo lugar.
- **D2 — A linha sai também com zero.** Uma lista vazia é omitida; se a linha também fosse, não daria para separar "nenhum achado" de
  "ninguém conferiu", que é a dúvida que a #294 deixou.
- **D3 — A casa é *What is recorded*.** `acceptance-tracking.md` e `SKILL.md` só apontam para ela.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| O que se registra dos achados | `execute-backlog` (`references/execution-flow.md`) | já é a casa; ganha a linha |
| A conferência antes do pull request | `execute-backlog` (`references/acceptance-tracking.md`) | já é a casa; aponta para o registro |

## Risks / Trade-offs

- [A linha vira texto automático] → ela leva números, que precisam bater com as duas listas.
