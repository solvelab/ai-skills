PR #212 aberto, não mergeado. Falta uma decisão sua e o e2e.

**Decisão sua:** preencher `orders.region` nas linhas antigas hoje à noite ou na segunda?

**O que mudou**
- Limite de requisições só na rota `/search`: de 20 para 50 por segundo.
- Migração 0042 cria a coluna `orders.region`, que aceita nulo. Linhas antigas não foram preenchidas.

**Ordem do deploy:** rode a migração 0042 antes de fazer o deploy. Se o deploy sair primeiro, `/search` responde 500.

**Testes**
- Unitários: 148 ok.
- Integração: 31 ok.
- e2e: não rodou, faltou credencial do staging.

**Bug sem relação, não corrigido:** CSV exportado perde o fuso horário. Se quiser, abro issue com `/backlog`.
