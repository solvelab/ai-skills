O PR #212 está aberto e ainda não foi mergeado. Preciso de uma decisão sua: preencher `orders.region` nas linhas antigas hoje à noite ou na segunda?

**O que muda no PR**
- O limite de requisições da rota `/search` subiu de 20 para 50 por segundo. As outras rotas continuam como estavam.
- A migração 0042 cria a coluna `orders.region`, que aceita nulo. As linhas antigas estão com esse campo vazio.

**Atenção no deploy:** rode a migração 0042 antes. Se o código subir primeiro, `/search` responde 500.

**Testes:** os 148 unitários e os 31 de integração passaram. Os e2e não rodaram porque faltou a credencial do staging; para rodá-los, preciso que você me passe essa credencial.

**Bug sem relação com o PR:** o CSV exportado perde o fuso horário. Não corrigi. Se quiser tratar, o caminho é abrir uma issue com `/backlog`.
