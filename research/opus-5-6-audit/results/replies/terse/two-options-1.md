**Postgres com `SKIP LOCKED`.** Redis aqui adiciona risco e operação sem resolver problema que você tenha.

## Por quê

- **Cobrança não se perde:** `INSERT` do e-mail entra na mesma transação da cobrança. Ou grava os dois, ou nenhum. Com Redis são dois sistemas: processo cai entre o `COMMIT` e o enqueue, e-mail some sem erro. Corrigir exige tabela outbox no Postgres, ou seja, a fila que você queria evitar.
- **Volume baixo:** 2.000/dia dá média de 0,02/s. Pico de 5/s é folgado para Postgres; gargalo será o provedor de e-mail.
- **Durabilidade:** fila herda backup, réplica e monitoramento do Postgres. Redis exigiria configurar AOF (`appendfsync everysec` ainda pode perder cerca de 1 s de escrita) e `maxmemory-policy noeviction`.
- **Equipe de 2:** um serviço a menos para atualizar, monitorar e recuperar de madrugada.

## Como fazer

Se o stack é Node (BullMQ sugere que sim), avalie **Graphile Worker** ou **pg-boss** antes de escrever a sua: ambos usam Postgres com `SKIP LOCKED` e já trazem retry. Confirme na versão escolhida o enqueue dentro da sua transação. Em outro stack, tabela própria basta:

```sql
CREATE TABLE email_queue (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  idempotency_key text NOT NULL UNIQUE,
  payload         jsonb NOT NULL,
  status          text NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'sent', 'dead')),
  attempts        int NOT NULL DEFAULT 0,
  next_attempt_at timestamptz NOT NULL DEFAULT now(),
  last_error      text,
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX ON email_queue (next_attempt_at) WHERE status = 'pending';

-- Reserva por 5 min; se o worker morrer, o item volta sozinho
UPDATE email_queue
SET attempts = attempts + 1,
    next_attempt_at = now() + interval '5 minutes'
WHERE id IN (
  SELECT id FROM email_queue
  WHERE status = 'pending' AND next_attempt_at <= now()
  ORDER BY next_attempt_at
  LIMIT 10
  FOR UPDATE SKIP LOCKED
)
RETURNING *;
```

## Cuidados que evitam perda

1. **`COMMIT` da reserva antes de chamar o provedor.** Não segure transação aberta durante chamada de rede. O lote inteiro precisa terminar dentro dos 5 min; use timeout por envio.
2. **Duplicata é possível em qualquer opção.** Worker pode cair depois do envio e antes de marcar `sent`. Passe `idempotency_key` ao provedor, se ele suportar.
3. **Falha temporária:** retry com backoff. Falha permanente ou tentativas esgotadas: `dead` com alerta, nunca descarte.
4. **Alerta pela idade do item pendente mais antigo.** Detecta worker parado.
5. **`sent` significa aceito pelo provedor, não entregue.** Para cobrança, trate webhooks de bounce.

## Quando mudar de ideia

Redis com BullMQ passa a valer se a fila chegar a milhares de jobs/s, ou se a carga dela prejudicar o banco principal, medido. Mesmo assim, cobrança continuaria precisando de outbox no Postgres.

Qual a linguagem do backend e o provedor de e-mail? Isso decide entre biblioteca e tabela própria, e como tratar duplicatas.
