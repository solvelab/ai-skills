Faça a fila no próprio Postgres, com `SKIP LOCKED`. No seu caso, o Redis com BullMQ acrescenta risco e operação sem resolver nenhum problema que você tenha.

**Por quê**

1. **Não perder e-mail de cobrança.** Este é o argumento decisivo. No Postgres, a cobrança e o e-mail entram na mesma transação: ou os dois existem, ou nenhum. Com Redis são dois sistemas: se o processo cair depois do commit e antes de enfileirar, o e-mail some sem deixar rastro. Para corrigir isso você criaria uma tabela de outbox no Postgres, ou seja, a fila que o Redis deveria substituir.
2. **Durabilidade.** Com `synchronous_commit` ligado (o padrão), o Postgres só confirma depois de gravar em disco. No Redis, mesmo com AOF, a configuração usual (`everysec`) pode perder cerca de 1 segundo de dados.
3. **Volume.** 2.000 por dia dá um a cada 43 segundos, em média, e o pico de 5 por segundo é carga pequena para o Postgres. O gargalo provável será o limite do provedor de e-mail.
4. **Equipe de 2 pessoas.** Redis seria mais um serviço para monitorar, atualizar e fazer backup. O Postgres vocês já operam.

**O que a fila precisa ter**

- **Reserva curta:** o worker pega o item com `FOR UPDATE SKIP LOCKED`, marca como `processing` com um prazo (`locked_until`) e faz commit. Só depois chama o provedor. Não segure a transação aberta durante o envio.
- **Recuperação:** item em `processing` com prazo vencido volta para a fila. Sem isso, um worker que morre deixa o e-mail preso.
- **Retry com espera crescente** e, esgotadas as tentativas, status `failed` com alerta. Nunca apague a linha: um e-mail de cobrança parado sem ninguém saber equivale a um perdido.
- **Chave única por e-mail** (por exemplo, `invoice:123:due_reminder`), para não enfileirar duas vezes.
- **Prioridade** para cobrança, se a mesma fila enviar outros tipos.

**Uma duplicata ainda é possível.** Se o worker cair depois que o provedor aceitou o e-mail e antes de gravar `sent`, ele será reenviado. Isso vale também para o BullMQ. Se o provedor aceitar chave de idempotência, use a mesma chave única. Se não aceitar, prefira duplicar a perder.

Além disso, "aceito pelo provedor" não significa "entregue": trate os webhooks de bounce, ou a cobrança pode se perder fora da sua fila.

**Antes de escrever do zero**, considere uma biblioteca que já faz isso sobre Postgres. Como você citou BullMQ, suponho que usem Node, e nesse caso as candidatas são `pg-boss` e `graphile-worker`. Confirme na documentação da versão escolhida se dá para enfileirar dentro da sua transação, porque sem isso você perde o argumento principal.

**Quando rever a decisão:** se a fila chegar a milhares de jobs por segundo de forma contínua, ou se ela começar a prejudicar as consultas do banco principal, com medição que mostre isso.
