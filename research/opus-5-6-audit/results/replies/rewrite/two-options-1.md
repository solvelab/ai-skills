**Faça a fila no Postgres com `SKIP LOCKED`.** O motivo principal é não perder e-mail de cobrança. A carga baixa e a equipe pequena reforçam a escolha.

## Por quê

1. **Atomicidade.** No Postgres, a cobrança e o e-mail entram na mesma transação: ou os dois existem, ou nenhum. Com Redis são dois sistemas. Se o processo cair entre o `COMMIT` e o `queue.add()`, a cobrança existe e o e-mail sumiu, sem erro visível. Para corrigir isso você criaria uma tabela de outbox no Postgres, ou seja, a fila que o Redis deveria substituir.
2. **Durabilidade.** O Postgres, com a configuração padrão (`fsync` e `synchronous_commit` ligados), não perde transação confirmada numa queda do processo ou do servidor. O Redis com AOF em `everysec` pode perder cerca de 1 segundo de escritas. Dá para endurecer com `appendfsync always`, mas é mais uma configuração crítica para manter.
3. **Carga.** 2.000 por dia dá um a cada 43 segundos, em média. O pico de 5 por segundo são poucas transações curtas por e-mail, bem abaixo do que um Postgres comum suporta.
4. **Operação.** Redis traz mais um serviço para monitorar, atualizar, proteger e fazer backup, com 2 pessoas. O Postgres vocês já operam.

## Como fazer

```sql
CREATE TABLE email_jobs (
  id              bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  idempotency_key text NOT NULL UNIQUE,
  payload         jsonb NOT NULL,
  status          text NOT NULL DEFAULT 'pending'
                  CHECK (status IN ('pending', 'processing', 'sent', 'failed')),
  attempts        int NOT NULL DEFAULT 0,
  run_at          timestamptz NOT NULL DEFAULT now(),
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

Se o worker morrer, a reserva vence e outro worker pega o e-mail.

## Cuidados que valem para as duas opções

- **Envie fora da transação.** Reserve, faça `COMMIT`, chame o provedor e só então marque `sent`. O lote inteiro precisa terminar antes dos 5 minutos, então use timeout na chamada.
- **Pode haver e-mail duplicado.** Se o worker cair depois do envio e antes de marcar `sent`, o e-mail sai de novo. Passe a `idempotency_key` ao provedor, se ele aceitar. Para cobrança, duplicar é melhor que perder.
- **Limite as tentativas.** Use espera crescente e, ao esgotar, marque `failed` e gere um alerta. Sem alerta, `failed` é uma perda silenciosa.
- **Monitore o pendente mais antigo.** Um alerta acima de 10 minutos, por exemplo, detecta worker parado.
- **`sent` não significa entregue.** Significa que o provedor aceitou. Trate também os webhooks de bounce.

Antes de escrever o worker, avalie uma biblioteca pronta sobre Postgres. Se o projeto for Node, como o BullMQ sugere, veja o **pg-boss**, que já usa `SKIP LOCKED` e traz retry e dead letter. Confirme na documentação da versão escolhida se ela permite enfileirar dentro da sua transação, porque sem isso você perde a vantagem do item 1.

## Quando mudar de ideia

Reconsidere o Redis se a fila chegar a milhares de jobs por segundo, se ela começar a afetar as consultas do banco principal, ou se vocês já operarem Redis por outro motivo. Mesmo assim, mantenha o outbox no Postgres para os e-mails de cobrança.
