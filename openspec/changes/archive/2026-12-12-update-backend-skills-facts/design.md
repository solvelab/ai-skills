## Context

Lido no commit `0bb83a7` em 2026-12-12. Os blocos foram extraídos das skills, montados num serviço e executados com
FastAPI 0.141.1 (a versão fixada) e 0.168.0, em Python 3.11, 3.12 e 3.14.

## Goals / Non-Goals

**Goals:** o código publicado faz o que o texto ao lado dele afirma, nas versões fixadas e nas atuais.

**Non-Goals:** temas novos; reestruturar as skills; trocar de biblioteca.

## Decisions

- **D1 — O rótulo lê `scope["fastapi"]["effective_route_context"]` e cai em `route.path`.** Desde a 0.137 o
  `route.path` não traz o prefixo. A chave é interna do FastAPI, então o texto manda manter um teste sobre o rótulo.
- **D2 — Registrar `starlette.exceptions.HTTPException`.** A do FastAPI é subclasse dela: a base pega as duas.
- **D3 — Erros de valor viram 400 por tipo, não por texto.** `DataError`, `InvalidOperation` e `OverflowError` têm
  handler próprio; o resto do `SQLAlchemyError` continua 500.
- **D4 — Corpo inesperado do Consul não entra no cache negativo.** É uma resposta rápida; o cache negativo existe para
  o caminho que paga o timeout.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Métricas, rótulos e id da requisição | `observability` | already canonical |
| Envelope, handlers e limites da requisição | `python-rest-api` | already canonical |
| Cache negativo e fallback | `backend-resilience` | already canonical |
| Linha de base de testes negativos | `api-resilience-testing` | link para `python-rest-api` mantido |

## Risks / Trade-offs

- A chave interna do FastAPI pode mudar → há queda para `route.path`, e o teste pedido acusa a perda do prefixo.
- `OverflowError` como 400 pode esconder um defeito de cálculo do servidor → o handler registra o tipo do erro no log.
