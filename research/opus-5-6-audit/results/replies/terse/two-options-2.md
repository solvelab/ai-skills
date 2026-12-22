**Postgres com SKIP LOCKED.** Redis aqui adiciona risco e operação sem resolver nenhum problema que você tem.

**Por quê**
- **Não perder cobrança:** job entra na mesma transação da cobrança. Commit grava os dois, rollback desfaz os dois. Com Redis são dois sistemas: processo cai entre commit e enqueue, e-mail some. A correção clássica é tabela outbox no Postgres, ou seja, a fila que você já teria.
- **Durabilidade:** Postgres já tem WAL e, espero, backup. Redis exige configurar AOF; com `appendfsync everysec`, um crash pode perder cerca de 1 s de escritas.
- **Volume:** 2.000/dia dá média de 0,02/s. Pico de 5/s é carga trivial para Postgres.
- **Equipe de 2:** Redis é mais um serviço para monitorar, atualizar e restaurar.

**O que SKIP LOCKED não resolve**
- **Duplicata:** worker envia, cai antes de marcar `sent`, e o job roda de novo. Entrega é *at-least-once*, em BullMQ também. Use chave única por e-mail de negócio (ex.: `invoice:123:due_reminder`) e repasse como idempotency key, se o provedor suportar.
- **Aceito não é entregue:** bounce só aparece via webhook do provedor. Para cobrança, registre esse status.

**Desenho mínimo**

```sql
CREATE TABLE email_jobs (
  id           bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  dedupe_key   text NOT NULL UNIQUE,
  payload      jsonb NOT NULL,
  status       text NOT NULL DEFAULT 'pending'
               CHECK (status IN ('pending', 'processing', 'sent', 'failed')),
  attempts     int NOT NULL DEFAULT 0,
  run_at       timestamptz NOT NULL DEFAULT now(),
  last_error   text
);
CREATE INDEX ON email_jobs (run_at) WHERE status IN ('pending', 'processing');

-- captura com lease de 5 min; job de worker morto volta sozinho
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

- Commit da captura **antes** de chamar o provedor; não segure transação aberta durante HTTP.
- Timeout do lote inteiro menor que o lease, senão outro worker reenvia.
- Falha temporária: volta a `pending` com backoff em `run_at`. Falha permanente ou limite de tentativas: `failed`, com alerta. Nunca apague.
- Alerta também para job pendente mais antigo que X minutos: pega worker parado.

**Antes de escrever à mão:** se a stack é Node (BullMQ sugere que sim), avalie `pg-boss` ou `graphile-worker`. Ambos usam SKIP LOCKED e já trazem retry e agendamento. Eu começaria por `pg-boss`, desde que o enqueue rode dentro da sua transação; confirme na versão que instalar.

**Quando rever:** milhares de jobs por segundo sustentados, ou fila disputando recursos com o banco principal de forma medida. Você está muito longe disso.
