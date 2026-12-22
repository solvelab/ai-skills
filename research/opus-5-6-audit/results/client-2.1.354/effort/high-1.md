Defeitos em `effort-task.py`, só por leitura (não executei nada):

- **Linha 11:** `offset = page * PAGE_SIZE` com páginas começando em 1 faz a página 1 pular os primeiros 50 pedidos, que nunca aparecem. O certo é `(page - 1) * PAGE_SIZE`.
- **Linha 19:** `term` é interpolado direto no SQL, o que permite injeção de SQL. Um simples apóstrofo no termo já quebra a consulta.
- **Linha 22:** `tags=[]` é um default mutável, então todos os pedidos sem `tags` compartilham a mesma lista e acumulam `"reviewed"` a cada chamada.
- **Linha 23:** o `append` altera a lista recebida, então quem passou `tags` tem a própria lista modificada.
- **Linha 24:** a atribuição substitui `order["tags"]`, e as tags que o pedido já tinha são perdidas.
- **Linhas 31-33:** o teto de 30% é aplicado a cada desconto, não à soma. Com 30% de cupom e 30% de fidelidade, o desconto chega a 60%.
- **Linha 38:** `datetime.now()` não tem fuso e `created_at` tem, então a comparação da linha 39 sempre lança `TypeError`. O certo é `datetime.now(timezone.utc)`.
- **Linhas 43-46:** a checagem e o `UPDATE` não são atômicos. Duas reservas simultâneas podem passar pela checagem e deixar o estoque negativo. O certo é um `UPDATE ... WHERE available >= %s`, conferindo as linhas afetadas.
- **Linha 44:** se o SKU não existe e `query_one` devolve `None` (depende da biblioteca de `db`), `row["available"]` lança `TypeError` em vez de a função retornar `False`.
- **Linhas 53-55:** qualquer erro do gateway é engolido e o pedido vira `"paid"` mesmo sem cobrança.
- **Linha 61:** a validação compara só o reembolso atual com o total e ignora `order["refunded"]`. Dois reembolsos de 60 num pedido de 100 passam e devolvem 120.

**Falta de validação de entrada** (só é defeito se quem chama não valida antes):

- **Linha 19:** `%` e `_` em `term` funcionam como curingas, então buscar `%` traz qualquer pedido com nota. Parametrizar a consulta não resolve isso.
- **Linha 44:** `quantity` negativa passa na checagem e aumenta o estoque.
- **Linha 61:** `amount` zero ou negativo é aceito. Um valor negativo vai ao gateway e reduz o acumulado em `refunded`.
