## Context

Lido no commit `0bb83a7` em 2026-12-12. Os hooks recebem só o texto do prompt; a origem da mensagem não vem no evento
que eles leem.

## Goals / Non-Goals

**Goals:** lembrete só em mensagem que pode carregar um pedido.

**Non-Goals:** mudar as palavras que disparam os hooks em pedido humano.

## Decisions

- **D1 — Reconhecer pelo começo do texto.** Um pedido humano que cita um aviso no meio continua disparando.
- **D2 — O teste entra no `SKIP` que cada hook já tem.** É o ponto por onde toda decisão passa. Nenhum módulo
  compartilhado: os hooks são arquivos independentes por desenho.
- **D3 — Mensagem de outra sessão da pessoa continua disparando.** Ela chega como `<cross-session-message>` e pode
  trazer um pedido de verdade. Não é aviso nem relatório, e está fora do escopo da issue.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Rito de backlog | `backlog` | already canonical; o hook só lembra |
| Rito de verificação | `verify-before-claiming` | already canonical; o hook só lembra |

## Risks / Trade-offs

- O formato dessas mensagens é do Claude Code e pode mudar → o hook volta a lembrar, sem bloquear nada.
- Uma pessoa que cole um aviso no começo do prompt e peça código depois dele não recebe o lembrete → no histórico
  medido isso não aconteceu nenhuma vez em 2.472 prompts humanos.
