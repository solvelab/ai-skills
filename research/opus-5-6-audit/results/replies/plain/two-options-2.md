**Recomendo a fila no Postgres, com `SKIP LOCKED`.** O volume é baixo, e o requisito de não perder cobrança pesa a favor dele.

## Por quê

1. **Não perder cobrança:** com o Postgres, você grava a cobrança e o e-mail na mesma transação: ou os dois existem, ou nenhum. Com Redis são dois sistemas: se o processo cair entre o `COMMIT` e o `queue.add()`, a cobrança existe e o e-mail some sem aviso. Para corrigir isso, você precisaria de uma tabela outbox no Postgres, ou seja, da fila que queria evitar.
2. **Volume:** 2.000 por dia dá cerca de 0,02 por segundo em média. Mesmo o pico de 5 por segundo é pouco para o Postgres; o gargalo tende a ser o provedor de e-mail.
3. **Operação:** Redis seria mais um serviço para monitorar, atualizar e recuperar, com 2 pessoas. Também exige configurar a persistência: com AOF em `everysec`, uma queda pode perder cerca de 1 segundo de escritas.

O BullMQ traz prontos retry, backoff, rate limit e painel. Mas, se vocês usam Node, **pg-boss** ou **Graphile Worker** cobrem boa parte disso sobre o Postgres. Eu avaliaria um deles antes de escrever a fila à mão, confirmando que permite enfileirar dentro da sua transação.

## Se fizer à mão

```sql
UPDATE email_jobs
SET status = 'sending',
    attempts = attempts + 1,
    locked_until = now() + interval '5 minutes'
WHERE id IN (
  SELECT id FROM email_jobs
  WHERE (status = 'pending' AND run_at <= now())
     OR (status = 'sending' AND locked_until < now())
  ORDER BY priority, run_at
  LIMIT 10
  FOR UPDATE SKIP LOCKED
)
RETURNING *;
```

- **Envie fora da transação:** reserve o job, faça commit, envie e só então marque `sent`. O `locked_until` recupera jobs de um worker que morreu e deve ser maior que o tempo de envio do lote.
- **Trate duplicatas:** se o worker cair após o envio e antes de marcar `sent`, o e-mail sai de novo. Use uma chave única por e-mail lógico (ex.: `invoice:123:reminder-1`) no banco e, se o provedor aceitar, também como chave de idempotência. Sem esse suporte, resta um pequeno risco de duplicata, melhor que perder a cobrança.
- **Não descarte falhas:** use retry com backoff e, ao esgotar as tentativas, marque `failed` e gere um alerta.
- **Monitore o job pendente mais antigo:** isso revela um worker parado.
- **Priorize cobrança** sobre e-mails menos importantes.

A fila garante a entrega ao provedor, não ao destinatário. Para cobrança, processe também os webhooks de bounce e rejeição.

## Quando reconsiderar

Redis passa a fazer sentido com volume sustentado de centenas ou milhares de jobs por segundo, se a fila começar a prejudicar o banco principal, ou se vocês já operarem Redis por outro motivo. Mesmo assim, a cobrança ainda precisaria da outbox no Postgres.

Qual é a linguagem do backend? Com isso, indico a biblioteca ou confirmo se vale fazer à mão. Se quiser seguir, o próximo passo é registrar o item com `/backlog`.
