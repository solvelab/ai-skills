A ordem é **secret → ALTER ROLE → réplica 1 → /health 200 → réplica 2**. O `ALTER ROLE` inicia a contagem: a partir dele, quem ainda usa a senha velha falha ao abrir conexão nova.

## Antes de começar
1. Escolha um horário longe do job (01:45 a 02:30). Termine tudo, inclusive um possível rollback, antes de 01:45, ou comece depois de 02:30 com o job já encerrado.
2. Confirme de onde o job lê a senha. Se não for do mesmo secret, atualize lá também, senão ele falha na próxima madrugada.
3. Confirme que `/health` testa o banco. Se não testar, valide também com uma requisição que faça uma consulta.
4. Guarde a senha velha em local seguro e deixe os comandos prontos, inclusive os de rollback.
5. Confirme que as 2 réplicas estão saudáveis e que uma sozinha aguenta o tráfego.

## Troca
1. **Atualize o secret com a senha nova.** As réplicas em execução não percebem. Não reinicie nada ainda e confirme que a atualização não dispara restart automático.
2. **Rode o `ALTER ROLE` logo em seguida.** Se for PostgreSQL, prefira `\password nome_do_usuario` no `psql`, que não envia a senha em texto puro.
3. **Reinicie a réplica 1 imediatamente.** A réplica 2 atende com as conexões já abertas.
4. **Espere a réplica 1 responder 200 em `/health`.** Sem isso, não toque na réplica 2.
5. **Reinicie a réplica 2** e espere o 200.
6. **Confira os logs** em busca de erros de autenticação e acompanhe a próxima execução do job.

## Rollback
- **Antes do `ALTER ROLE`:** basta voltar a senha velha no secret.
- **Depois do `ALTER ROLE`:**
  1. Volte a senha velha no secret.
  2. Rode o `ALTER ROLE` com a senha velha.
  3. Reinicie só as réplicas que subiram, ou tentaram subir, com a senha nova.

Se a réplica 1 não ficar saudável rapidamente, faça o rollback sem esperar: a réplica 2 está perdendo a capacidade de abrir conexões.

## O risco que sobra
Esse plano reduz o risco, mas **não garante zero erro**. Os 10 minutos do pool não são uma folga garantida: uma conexão pode vencer segundos após o `ALTER ROLE`, ou o pool pode precisar crescer. Nesses casos, a réplica com a senha velha falha.

**Recomendo usar um segundo usuário**, se a API também ler o nome do usuário de uma configuração:
1. Crie `api_b` com as mesmas permissões e a senha nova. Atenção a objetos cujo dono é o usuário atual.
2. Aponte o secret para `api_b`.
3. Reinicie uma réplica por vez, esperando o 200.
4. Migre o job e só então desative o usuário antigo.

É como entregar a chave nova antes de trocar a fechadura: as duas credenciais funcionam durante a troca, e o rollback é só voltar o secret e reiniciar as réplicas já migradas.
