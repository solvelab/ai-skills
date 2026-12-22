A ordem é **secret → ALTER ROLE → réplica 1 → /health → réplica 2**. O secret vem primeiro porque gravá-lo não afeta quem já está rodando. O ponto crítico é o ALTER ROLE: a partir dele, as réplicas ainda não reiniciadas falham ao abrir conexão nova.

## Antes
1. Escolha um horário fora de 01:45–02:30, com folga para terminar tudo, inclusive um rollback. Se for depois das 02:30, confirme que o job acabou.
2. Confirme de onde o job lê a senha. Se não for do mesmo secret, atualize lá também, junto com o passo 5.
3. Guarde a senha velha e confirme que as 2 réplicas respondem 200 em `/health`.
4. Garanta que nada reinicie a API durante a troca (deploy, autoscaling, restart automático ao mudar o secret).

## Troca
5. Grave a senha nova no secret, **sem reiniciar nada**.
6. Rode o `ALTER ROLE` logo em seguida. Entre os passos 5 e 6, uma réplica que reiniciar não conecta.
7. Teste uma conexão nova com a senha nova. Se falhar, faça o rollback.
8. Reinicie a réplica 1 imediatamente.
9. Espere a réplica 1 responder 200 em `/health`. Se esse endpoint não consulta o banco, teste também uma rota que consulte.
10. Reinicie a réplica 2 e faça a mesma verificação.

## Depois
11. Procure erros de autenticação nos logs da API e do banco por mais de 10 minutos, o que cobre um ciclo do pool.
12. Confira a próxima execução do job.

## Rollback
1. Volte a senha velha no secret.
2. Volte a senha velha com `ALTER ROLE`.
3. Reinicie, uma por vez e esperando o 200, só as réplicas que subiram com a senha nova. As demais ainda têm a senha velha em memória.

## O risco que sobra
Os 10 minutos do pool **não são uma folga garantida**: uma conexão pode vencer segundos depois do ALTER ROLE, e a réplica ainda não reiniciada começa a dar erro. Seja rápido entre os passos 6 e 10, mas sem pular o `/health`.

Se nenhum erro for aceitável, recomendo **usar um segundo usuário** em vez de trocar a senha do atual:

1. Crie o usuário novo com as mesmas permissões, com atenção a quem é dono das tabelas.
2. Coloque usuário e senha novos no secret.
3. Reinicie uma réplica por vez, com o mesmo `/health`.
4. Migre o job.
5. Desative o usuário velho quando ninguém mais o usar.

Assim, as duas credenciais valem ao mesmo tempo e a pressa some. Isso exige que a API também leia o nome do usuário de uma configuração.
