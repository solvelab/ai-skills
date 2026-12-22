O PR #212 está aberto e ainda não foi mergeado. Ele aumenta o limite de requisições da rota `/search` de 20 para 50 por segundo; as outras rotas não mudam.

**Ordem do deploy:** rode a migração 0042 antes de subir o código. Sem ela, `/search` responde 500. A migração cria a coluna `orders.region`, que aceita nulo. As linhas antigas continuam sem valor nessa coluna.

**Testes:** os 148 unitários e os 31 de integração passaram. Os e2e não rodaram, porque faltou a credencial do staging.

**Bug encontrado, não corrigido:** o CSV exportado perde o fuso horário. Não tem relação com este PR, então deixei como está. Sugiro abrir uma issue separada.

**Preciso da sua decisão:** você quer preencher `orders.region` nas linhas antigas hoje à noite ou na segunda?
