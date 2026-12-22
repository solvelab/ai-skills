O ponto crítico é o `ALTER ROLE`: a partir dele, a réplica ainda não reiniciada só se sustenta nas conexões já abertas. Por isso, o secret muda antes, e os reinícios vêm logo depois.

## Antes de começar
1. Escolha um horário **fora de 01:45-02:30**, com folga para terminar tudo, inclusive um rollback, antes de 01:45. Se não der, comece depois das 02:30, com o job já encerrado.
2. Confirme três coisas que as anotações não dizem:
   - **De onde o job lê a senha.** Se não for do mesmo secret, atualize essa cópia também, ou ele falhará na madrugada.
   - **Se `/health` testa o banco.** Se não testar, o 200 não prova que a senha nova funciona; faça também uma requisição que consulte o banco.
   - **Se alterar o secret reinicia a API automaticamente.** Se sim, desative isso durante a troca.
3. Guarde a senha velha e deixe prontos os comandos de troca e de rollback.

## Troca
1. **Atualize o secret com a senha nova.** As réplicas em execução não são afetadas, mas uma que reiniciar agora não conecta. Siga logo para o próximo passo.
2. **Execute o `ALTER ROLE` com a senha nova.** As conexões abertas continuam, mas as novas com a senha velha falham.
3. **Reinicie a réplica 1 imediatamente.** A réplica 2 atende sozinha enquanto isso.
4. **Espere a réplica 1 responder 200 em `/health`.** Se ela não responder, não reinicie a réplica 2: faça o rollback.
5. **Reinicie a réplica 2** e espere o 200.
6. **Confira os logs** das duas réplicas em busca de erros de autenticação e, depois, o resultado da próxima execução do job.

**Os passos 2 a 5 devem levar bem menos de 10 minutos.** Esse prazo não é garantido: conexões podem vencer antes, e o pool pode abrir novas sob carga. Nesse caso, a réplica 2 pode apresentar erros antes de ser reiniciada.

## Rollback
1. Execute o `ALTER ROLE` com a senha velha. Isso protege primeiro a réplica que ainda usa essa senha.
2. Volte o secret para a senha velha.
3. Reinicie só as réplicas que iniciaram com a senha nova, uma por vez, esperando o 200 entre elas.
4. Se você atualizou uma cópia separada da senha para o job, reverta-a também.

## Alternativa mais segura
Se você não puder tolerar nenhum erro nessa janela, crie um **segundo usuário** com as mesmas permissões e a senha nova. Aponte o secret para ele, reinicie uma réplica por vez, migre o job e só então desative o usuário antigo. Assim, as duas credenciais funcionam durante a troca. Isso exige que o usuário também seja configurável e que você confira as permissões e a propriedade dos objetos.
