O PR #212 está aberto e ainda não foi mergeado. **A migração 0042 precisa rodar antes do deploy**, senão `/search` responde 500.

**O que muda**
- O limite de requisições da rota `/search` sobe de 20 para 50 por segundo. As outras rotas continuam como estavam.
- A migração 0042 cria a coluna `orders.region`, que aceita nulo. Os pedidos antigos ficam com `region` vazia até serem preenchidos.

**Testes**
- Os 148 testes unitários e os 31 de integração passaram.
- Os e2e não rodaram, porque faltou a credencial do staging. Com ela, dá para rodá-los antes do merge.

**Bug sem relação com o PR**
- O CSV exportado perde o fuso horário. Não corrigi, e ele precisa de uma issue própria.

**Preciso da sua decisão:** preenchemos `orders.region` nas linhas antigas hoje à noite ou na segunda (28/12)? Nos dois casos, a migração 0042 precisa ter rodado antes. Se algo já depende da região dos pedidos antigos, escolha hoje à noite. Se não, a segunda serve, porque a coluna aceita nulo. Não tenho registro de quantas linhas são nem de quem lê esse campo.
