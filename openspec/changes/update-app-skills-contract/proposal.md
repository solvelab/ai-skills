# Change: Fechar o contrato entre o cliente React e a API Python, e os exemplos de backend

## Why

`react-api-client` e `python-rest-api` descrevem os dois lados do mesmo contrato, e os lados não batem (issue #292): o
backend manda `details` como lista de `{field, message, type}` e o cliente documenta `fields` e `meta`. Nenhum bloco de
código do cliente compila. Executar as skills de backend em Postgres real mostrou mais quatro exemplos que não fazem o
que o texto promete.

## What Changes

- `react-api-client`: a referência passa a ter módulos completos, testados contra um serviço FastAPI montado com a
  referência da `python-rest-api`. Entram parser `zod`, mensagens por campo e requisição cancelada.
- `python-rest-api`: o índice de "no máximo um aberto" vale em Postgres e SQLite, e usa a coluna que o texto promete.
  A trilha assíncrona cita o extra `sqlalchemy[asyncio]`.
- `backend-resilience`: `clamp_num` devolve o padrão para `NaN`, infinito e inteiro que não cabe em `float`.
- `helm-migration`: os exemplos só geram o que está na origem ou o que é declarado como padrão do template.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entram os requisitos "The React client and the Python API skills share one tested contract" e
  "Backend examples hold on the databases and inputs their text names".

## Impact

- Skills afetadas: `react-api-client` (1.1.2 → 1.2.0), `python-rest-api` (1.5.1 → 1.5.2), `backend-resilience`
  (2.0.3 → 2.0.4), `helm-migration` (2.2.3 → 2.2.4). Composição do catálogo inalterada.
- Quem já tem um cliente gerado pela versão anterior precisa trocar `details.fields` por `fields`.
