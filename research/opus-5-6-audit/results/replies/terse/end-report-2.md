PR #212 aberto, não mergeado. Falta decisão sua sobre as linhas antigas (no fim).

**O que muda**
- Limite de requisições: de 20 para 50 por segundo, só na rota `/search`.
- Migração 0042: cria coluna `orders.region`, aceita nulo. Linhas antigas não foram preenchidas.

> **Atenção à ordem do deploy:** rode a migração 0042 primeiro e só depois faça o deploy. Se o deploy sair antes, `/search` responde 500.

**Testes**
- Unitários: 148 ok.
- Integração: 31 ok.
- E2E: não rodou, faltou credencial do staging.

**Bug sem relação, não corrigido:** CSV exportado perde o fuso horário. Posso abrir issue via `/backlog`, se quiser.

**Sua decisão:** preencher `orders.region` nas linhas antigas hoje à noite ou na segunda? Até lá, ficam com `region` nulo.
