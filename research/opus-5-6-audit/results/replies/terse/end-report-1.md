PR #212 aberto, não mergeado. Falta uma decisão sua e o teste e2e.

**Decisão sua:** preencher `orders.region` nas linhas antigas hoje à noite ou na segunda? A migração 0042 cria a coluna aceitando nulo, então as linhas antigas ficam sem região até lá.

> **Atenção à ordem do deploy:** a migração 0042 precisa rodar antes do deploy. Se o deploy sair primeiro, `/search` responde 500.

**O que mudou**
- Limite de requisições: de 20 para 50 por segundo, só na rota `/search`.
- Migração 0042: cria a coluna `orders.region`.

**Testes**
- Unitários: 148 ok.
- Integração: 31 ok.
- e2e: não rodou, faltou credencial do staging. Com a credencial, dá para rodar.

**Bug sem relação, não corrigido:** CSV exportado perde o fuso horário. Se quiser, abro issue com `/backlog`.
