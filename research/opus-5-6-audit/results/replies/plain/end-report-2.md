O PR #212 está aberto e ainda não foi mergeado. Os testes unitários (148) e de integração (31) passaram, mas os e2e não rodaram porque faltou a credencial do staging.

**O que muda**
- O limite de requisições da rota `/search` sobe de 20 para 50 por segundo. As outras rotas ficam como estavam.
- A migração 0042 cria a coluna `orders.region`, que aceita nulo. Os pedidos antigos continuam com ela vazia.

**Cuidado no deploy:** rode a migração 0042 antes de publicar o código. Na ordem inversa, `/search` responde erro 500.

**Preciso que você decida:** preenchemos `orders.region` nos pedidos antigos hoje à noite ou na segunda (28/12)? Até lá, eles ficam sem região.

**Pendências**
- **Testes e2e:** para rodá-los, preciso da credencial do staging. Recomendo fazer isso antes do merge.
- **Bug sem relação com este PR:** o CSV exportado perde o fuso horário das datas. Não corrigi; se quiser, abro um item no backlog com `/backlog`.
