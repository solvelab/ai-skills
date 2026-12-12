# Change: Corrigir exemplos e fatos errados das skills de backend

## Why

Quatro skills de backend publicam código e comportamento que não se confirmam ao executar, já nas versões que elas
declaram ter verificado (issue #276). Um serviço montado com os blocos da `master` cumpre 7 de 21 promessas:

- `observability`: o rótulo da métrica perde o prefixo do `include_router`, então `/api/v1` e `/api/v2` viram uma série
  só, e uma exceção não tratada não é contada.
- `python-rest-api`: o handler registra a `HTTPException` do FastAPI, e o roteamento levanta a do Starlette; 404 e 405
  saem fora do envelope. `settings` é usado sem import, o que quebra o próprio handler de erro 500. `DataError`,
  `InvalidOperation` e `OverflowError` dão 500 onde o texto promete 400.
- `backend-resilience`: o cliente do Consul promete nunca lançar e lança com cinco corpos de resposta 200.
- `api-resilience-testing`: publica 400 para corpo muito aninhado. No Python 3.12 e 3.14 é 500.

## What Changes

- As quatro skills e suas referências passam a trazer o código que cumpre o que o texto promete.
- `scripts/selftest-validate-skills.py` acha a data da probe da `observability` por padrão. Com a data literal, quatro
  mutações paravam de detectar defeito assim que a skill fosse reconferida.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "Backend reference code keeps the promises its text makes".

## Impact

- Skills afetadas: `observability` (1.0.0 → 1.0.1), `python-rest-api` (1.5.0 → 1.5.1), `backend-resilience`
  (2.0.2 → 2.0.3), `api-resilience-testing` (1.3.3 → 1.3.4). Composição do catálogo inalterada.
- Quem copiou o handler da `python-rest-api` ganha o envelope em 404 e 405 ao atualizar.
