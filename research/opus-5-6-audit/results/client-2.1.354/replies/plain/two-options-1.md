**Faça no Postgres, com `SKIP LOCKED`.** O volume é baixo e, para cobrança, o Postgres dá uma garantia que o Redis não dá sozinho.

## Por quê

**1. O e-mail não se perde entre o banco e a fila.** Este é o motivo decisivo. Com Redis, você grava a cobrança no Postgres e depois publica o job em outro sistema. Se o processo cair entre os dois passos, a cobrança existe e o e-mail nunca sai. No Postgres, os dois entram na mesma transação: ou ambos existem, ou nenhum.

Para ter isso com BullMQ, você precisaria de uma tabela *outbox* no Postgres, ou seja, uma fila no Postgres para alimentar a fila no Redis.

**2. O volume é pequeno.** São 2.000 por dia, cerca de 1 a cada 43 segundos em média. O pico de 5/s gera poucas dezenas de operações curtas por segundo. O gargalo provável será o limite do provedor de e-mail.

**3. São só 2 pessoas.** Redis é mais um serviço para monitorar, atualizar e recuperar. E, para não perder jobs, exige configurar persistência (AOF) e `maxmemory-policy noeviction`. Mesmo com o AOF usual (`everysec`), uma queda pode perder cerca de 1 segundo de dados. O Postgres já deve ter backup e monitoramento.

## Como fazer

```sql
CREATE TABLE email_jobs (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  idempotency_key text NOT NULL UNIQUE,   -- ex.: 'invoice:123:due_reminder'
  payload         jsonb NOT NULL,
  status          text NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'processing', 'sent', 'dead')),
  attempts        int NOT NULL DEFAULT 0,
  run_at          timestamptz NOT NULL DEFAULT now(),  -- também é o fim da reserva
  last_error      text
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

- **Envie fora da transação:** reserve, faça commit, envie e depois marque `sent`. Assim, um provedor lento não segura locks.
- **Queda do worker:** a reserva vence e outro worker pega o job. O lote precisa terminar bem antes dos 5 minutos.
- **Falhas:** volte para `pending` com espera crescente. Após N tentativas, marque `dead` e **gere um alerta**.
- **Monitoramento:** alerte também pela idade do job pendente mais antigo, para detectar um worker parado.

**Pode haver duplicata:** se o worker cair depois do envio e antes de marcar `sent`, o e-mail sai duas vezes. Nenhuma das opções elimina isso. Se o provedor aceitar chave de idempotência, envie a sua.

"Enviado" também não significa "entregue": para cobrança, trate os webhooks de *bounce* do provedor.

## Antes de escrever do zero

Se vocês usam Node (suponho, pelo BullMQ), avalie o **pg-boss** ou o **Graphile Worker**. Ambos usam `SKIP LOCKED` e já trazem retentativas e agendamento. Eu começaria por um deles, confirmando na documentação que a versão escolhida permite enfileirar **dentro da sua transação**, pois é isso que protege a cobrança.

## Quando mudar para Redis

Reconsidere se a fila chegar a milhares de jobs por segundo, se ela afetar de forma mensurável o banco principal ou se o Redis já entrar por outro motivo. Mesmo assim, mantenha a *outbox* no Postgres para cobrança.

Se quiser seguir, o próximo passo é registrar o item com `/backlog`. Para isso, preciso saber qual é a linguagem do projeto e o provedor de e-mail.
