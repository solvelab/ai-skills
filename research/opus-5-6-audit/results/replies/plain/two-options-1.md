**Recomendo a fila no próprio Postgres, com `SKIP LOCKED`.** O motivo principal é não perder cobrança; a carga nem chega a pesar na decisão.

## Por quê

**1. Atomicidade.** No Postgres, a cobrança e o e-mail entram na mesma transação: ou os dois existem, ou nenhum.

Com Redis são dois sistemas. Se o processo cair entre o `COMMIT` da cobrança e o `queue.add()`, a cobrança existe e o e-mail nunca sai, sem nenhum erro registrado. A correção é gravar o e-mail numa tabela do Postgres e depois repassá-lo ao Redis (padrão *outbox*). Ou seja, você faria a fila no Postgres de qualquer jeito, com um Redis a mais.

**2. Durabilidade.** O Postgres, na configuração padrão, só confirma o commit depois de gravar em disco. O Redis precisa de ajuste: com AOF em `everysec`, você pode perder cerca de 1 segundo de dados numa queda. Também exige `maxmemory-policy noeviction`, para não descartar jobs.

**3. Carga.** 2.000 por dia dá um e-mail a cada 43 segundos, em média. O pico de 5/s são poucas transações curtas por segundo, algo pequeno para um Postgres 16 saudável. O gargalo provável é o provedor de e-mail.

**4. Equipe.** Para 2 pessoas, Redis é mais um serviço para monitorar, atualizar e recuperar às 3h da manhã. No Postgres, a fila já entra no backup e se investiga com `SELECT`.

## O desenho mínimo

```sql
CREATE TABLE email_jobs (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  idempotency_key text NOT NULL UNIQUE,   -- ex.: 'invoice-123-due-reminder'
  payload         jsonb NOT NULL,
  status          text NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'processing', 'sent', 'failed')),
  attempts        int NOT NULL DEFAULT 0,
  run_at          timestamptz NOT NULL DEFAULT now(),
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX ON email_jobs (run_at) WHERE status IN ('pending', 'processing');

-- O worker reserva um lote por 5 minutos
UPDATE email_jobs
SET status = 'processing',
    attempts = attempts + 1,
    run_at = now() + interval '5 minutes'
WHERE id IN (
  SELECT id FROM email_jobs
  WHERE status IN ('pending', 'processing') AND run_at <= now()
  ORDER BY run_at
  LIMIT 10
  FOR UPDATE SKIP LOCKED
)
RETURNING *;
```

Se o worker morrer, a reserva vence e outro worker pega o job.

## Os cuidados que evitam perda

- **Envie fora da transação:** reserve, faça commit, envie e só então marque `sent`. Uma chamada HTTP lenta não deve segurar lock no banco.
- **Aceite que pode haver duplicata:** se o worker cair depois de enviar e antes de marcar `sent`, o e-mail sai de novo. Passe a `idempotency_key` ao provedor, se ele suportar. Para cobrança, duplicar é melhor que perder.
- **Retry com limite:** use espera crescente e, após N tentativas, marque `failed`, inclusive nos jobs cuja reserva venceu.
- **Alerta:** avise quando houver job `failed` ou pendente há mais de 15 minutos. Sem isso, o e-mail não some do banco, mas ninguém percebe que não saiu.
- **Bounces:** `sent` significa "o provedor aceitou", não "o cliente recebeu". Trate os webhooks de bounce para cobrança.

## Antes de escrever código

Se vocês usam Node (suponho que sim, pelo BullMQ), avaliem o **pg-boss**. Ele usa Postgres com `SKIP LOCKED` e já traz retry, backoff e dead letter. Confirmem na versão escolhida se dá para inserir o job **dentro da sua transação**, pois essa é a vantagem central. Se der, prefiro ele à fila manual.

## Quando eu mudaria para Redis

- Volume sustentado de milhares de jobs por segundo.
- A fila comprovadamente atrapalhando o banco principal.
- Redis já em produção por outro motivo, e ainda assim com outbox para cobrança.

Se decidir seguir, o próximo passo é abrir o item com `/backlog`. Qual é a linguagem do backend e o provedor de e-mail? Isso define entre pg-boss e a tabela manual, e se há idempotência no envio.
