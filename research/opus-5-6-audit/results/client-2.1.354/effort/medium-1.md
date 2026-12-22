Encontrei estes defeitos em `effort-task.py`, só por leitura; não executei nada.

**Defeitos certos**

- `effort-task.py:11`: o offset é `page * PAGE_SIZE`, mas as páginas começam em 1. A página 1 pula os 50 primeiros pedidos, que nunca aparecem. O certo é `(page - 1) * PAGE_SIZE`.
- `effort-task.py:19`: `term` é interpolado direto no SQL, o que permite SQL injection. Um simples apóstrofo na busca já quebra a query.
- `effort-task.py:22`: o default mutável `tags=[]` é compartilhado entre chamadas. "reviewed" se acumula a cada chamada, e pedidos diferentes ficam com a mesma lista.
- `effort-task.py:31-33`: o teto é aplicado a cada desconto, não à soma. Com cupom de 30% e fidelidade de 30%, o desconto chega a 60%, o dobro do máximo.
- `effort-task.py:38-39`: `datetime.now()` não tem fuso e `created_at` tem. A comparação lança `TypeError` sempre. O certo é `datetime.now(timezone.utc)`.
- `effort-task.py:43-46`: há uma condição de corrida entre o SELECT e o UPDATE. Duas reservas simultâneas passam na checagem e o estoque fica negativo. O certo é um UPDATE atômico com `AND available >= %s`, conferindo as linhas afetadas.
- `effort-task.py:53-55`: qualquer erro do gateway é engolido e o pedido vira "paid" mesmo sem cobrança.
- `effort-task.py:61`: a checagem ignora o que já foi reembolsado em `order["refunded"]`. Dois reembolsos de 100% passam, e o total devolvido supera o valor do pedido.

**Casos de borda (dependem do contrato com quem chama)**

- `effort-task.py:23`: quando o chamador passa uma lista, o `append` altera a lista original dele.
- `effort-task.py:24`: as tags que o pedido já tinha são sobrescritas, embora a função se chame `add_tags`.
- `effort-task.py:44`: com um SKU inexistente, se `query_one` devolver `None`, ocorre `TypeError` em vez de `False`.
- `effort-task.py:44-46`: uma `quantity` negativa passa na checagem e aumenta o estoque.
- `effort-task.py:61-64`: um `amount` zero ou negativo é aceito, vai para o gateway e, se negativo, reduz `refunded`.
