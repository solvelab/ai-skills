A ordem é **secret → ALTER ROLE → réplica 1 → `/health` 200 → réplica 2**. O secret vem primeiro porque só é lido na inicialização, então trocá-lo não afeta as réplicas que já estão rodando.

**Risco:** os 10 minutos do pool não são uma folga garantida. Uma conexão aberta há 9 minutos será reaberta 1 minuto após o `ALTER ROLE` e falhará na réplica ainda não reiniciada. O pool também pode abrir conexões novas num pico de carga.

## Antes de começar
1. Escolha um horário longe de 01:45–02:30. Se for depois, confirme que o job terminou.
2. Descubra de onde o job lê a senha. Se não for do mesmo secret, atualize lá também antes da próxima execução.
3. Confirme que:
   - alterar o secret não reinicia a API automaticamente;
   - `/health` testa o banco. Se não testar, o 200 não prova que a senha nova funciona; faça também uma requisição que consulte o banco.
4. Guarde a senha velha e deixe os comandos prontos, inclusive os de volta.

## Troca
Faça os passos 1 a 5 em sequência, sem pausas.

1. **Grave a senha nova no secret.** Se uma réplica reiniciar agora, não conecta até o passo 2.
2. **Rode o `ALTER ROLE` com a senha nova.** A partir daqui, conexões novas com a senha velha falham.
3. **Reinicie a réplica 1.** A réplica 2 atende sozinha.
4. **Espere a réplica 1 responder 200 em `/health`.** Se não responder, não toque na réplica 2: volte atrás.
5. **Reinicie a réplica 2** e espere o 200.
6. **Verifique:** acompanhe erros de autenticação nos logs por mais de 10 minutos, para cobrir um ciclo do pool, e confira a próxima execução do job.

## Para voltar atrás
1. Coloque a senha velha de volta no secret.
2. Rode o `ALTER ROLE` com a senha velha.
3. Reinicie, uma por vez e esperando o 200, só as réplicas que subiram com a senha nova. As outras ainda têm a velha em memória.
4. Se mudou a senha do job em outro lugar, reverta lá também.

## Se não puder haver nenhuma falha
Esse roteiro reduz o risco, mas não o elimina. **Eu recomendo usar um segundo usuário do banco**, com as mesmas permissões e a senha nova:

1. Crie o usuário e teste a conexão e as permissões, incluindo o acesso a objetos que pertencem ao usuário atual.
2. Aponte o secret para ele e reinicie as réplicas uma por vez, esperando o 200.
3. Migre o job.
4. Desative o usuário velho quando nada mais o usar.

Assim, as duas credenciais funcionam durante a troca, e nenhuma réplica fica com senha inválida. Isso exige que o nome do usuário também seja configurável na API.
