Postgres com SKIP LOCKED. Redis não compensa nesse cenário.

**Por quê**

- **Não perder cobrança:** job entra na mesma transação da cobrança. Commit grava os dois, rollback desfaz os dois. Com Redis são duas escritas em dois sistemas: processo cai entre elas, e-mail some. Corrigir isso exige tabela outbox no Postgres, ou seja, a fila que você já teria.
- **Durabilidade:** Postgres já tem WAL e, presumo, backup. Redis no padrão usa snapshot periódico; queda perde os últimos minutos. AOF com `everysec` ainda perde cerca de 1 s.
- **Volume:** 2.000/dia dá média de 0,02/s. Pico de 5/s é carga trivial para Postgres.
- **Equipe:** 2 pessoas não precisam de mais um serviço para monitorar, atualizar e restaurar.

**Núcleo da fila**

```sql
CREATE TABLE email_jobs (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  idempotency_key text NOT NULL UNIQUE,
  payload         jsonb NOT NULL,
  status          text NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'sending', 'sent', 'failed')),
  attempts        int NOT NULL DEFAULT 0,
  run_at          timestamptz NOT NULL DEFAULT now(),
  last_error      text
);

CREATE INDEX ON email_jobs (run_at) WHERE status IN ('pending', 'sending');

-- worker: pega o lote e reserva por 5 minutos
UPDATE email_jobs
SET status = 'sending', attempts = attempts + 1,
    run_at = now() + interval '5 minutes'
WHERE id IN (
  SELECT id FROM email_jobs
  WHERE status IN ('pending', 'sending') AND run_at <= now()
  ORDER BY run_at
  LIMIT 10
  FOR UPDATE SKIP LOCKED
)
RETURNING *;
```

Worker caiu no meio: reserva vence em 5 minutos, outro worker pega o job.

**Cuidados que valem para qualquer fila**

1. **Envio fora da transação.** Reserva, commit, chama provedor, marca `sent`. Lote precisa terminar antes dos 5 minutos.
2. **Duplicata é possível.** Worker pode cair depois do envio e antes do `sent`. Passe `idempotency_key` ao provedor, se ele suportar. Para cobrança, duplicar é melhor que perder.
3. **Retry com backoff e limite.** Falhou: volta para `pending` com `run_at` futuro. Esgotou tentativas: `failed` com alerta, nunca descarte silencioso.
4. **Alerta de fila parada:** job mais antigo vencido há mais de 10 minutos.
5. **`sent` não é entregue.** Trate webhook de bounce do provedor, senão cobrança se perde depois da fila.

Stack Node (BullMQ sugere isso): avalie `pg-boss` antes de escrever à mão. Usa SKIP LOCKED e já traz retry, backoff e dead letter. Confirme que a versão escolhida aceita inserir o job na sua transação; sem isso, perde a vantagem principal.

**Quando rever:** milhares de jobs por segundo sustentados, fila afetando a latência do banco principal, ou Redis já em produção por outro motivo. Mesmo aí, manteria outbox no Postgres para cobrança.

Próximo passo: qual linguagem e qual provedor de e-mail? Isso define `pg-boss` ou tabela própria, e como tratar duplicata.
