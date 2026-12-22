O PR #212 está aberto, ainda sem merge, e falta uma decisão sua sobre as linhas antigas de `orders`.

**O que muda**
- O limite de requisições da rota `/search` sobe de 20 para 50 por segundo. As outras rotas ficam como estavam.
- A migração 0042 cria a coluna `orders.region`, que aceita nulo. As linhas antigas não foram preenchidas e estão sem região.

**Atenção no deploy:** rode a migração 0042 antes. Se o código subir primeiro, `/search` responde 500.

**Testes**
- Unitários: 148 passaram.
- Integração: 31 passaram.
- E2e: não rodou, porque faltou a credencial do staging. O fluxo completo, portanto, ainda não foi verificado.

**Bug encontrado, não corrigido:** o CSV exportado perde o fuso horário. Não tem relação com este PR, então deixei de fora. Se quiser tratar, o caminho é abrir um item com `/backlog`.

**Preciso que você decida:** preenchemos `orders.region` nas linhas antigas hoje à noite ou na segunda (28/12)?
