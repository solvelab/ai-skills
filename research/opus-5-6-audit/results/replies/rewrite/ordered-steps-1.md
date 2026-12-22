A ordem é: secret, `ALTER ROLE`, réplica 1, `/health`, réplica 2. Atualizar o secret primeiro é seguro porque a API só o lê ao iniciar.

**Atenção:** essa ordem reduz o risco, mas não garante zero erro. Depois do `ALTER ROLE`, a réplica ainda não reiniciada falha assim que o pool abrir uma conexão. Isso pode levar até 10 minutos ou ser quase imediato, se uma conexão estiver perto de renovar ou se o pool crescer.

## Antes de começar
1. Escolha um horário de pouco tráfego, depois das 02:30, com folga para terminar (ou reverter) antes da 01:45 seguinte.
2. Confirme de onde o job lê a senha. Se não for do mesmo secret, inclua essa atualização no passo 5.
3. Confirme se `/health` consulta o banco. Se não consultar, o 200 não prova que a senha nova funciona; teste também um endpoint que use o banco.
4. Guarde a senha velha em local seguro e deixe os comandos prontos. Garanta que nenhum deploy ou restart automático ocorra durante a troca.

## Troca
Faça os passos 5 a 9 em sequência, sem pausa.

5. Atualize o secret com a senha nova, sem reiniciar nada. A partir daqui, uma réplica que reinicie sozinha não conecta até o passo 6.
6. Imediatamente depois, mude a senha no banco:
   ```sql
   ALTER ROLE usuario_da_api WITH PASSWORD 'senha_nova';
   ```
   No `psql`, prefira `\password usuario_da_api`, que evita enviar a senha em texto puro.
7. Reinicie a réplica 1. A réplica 2 segue atendendo com as conexões já abertas.
8. Espere a réplica 1 responder 200 em `/health` e passar no teste com banco. **Se falhar, não reinicie a réplica 2: reverta.**
9. Reinicie a réplica 2 e faça a mesma verificação.

## Depois
10. Procure erros de autenticação nos logs da API e do banco por mais de 10 minutos, para cobrir uma renovação completa do pool.
11. Antes da 01:45, teste a senha nova com a configuração do job, sem executá-lo. Depois das 02:30, confirme que ele rodou bem.

## Para voltar atrás
1. Volte a senha velha no secret.
2. Imediatamente depois, volte a senha velha com `ALTER ROLE`.
3. Reinicie, uma por vez e esperando o `/health`, só as réplicas que iniciaram com a senha nova. As que não reiniciaram ainda têm a senha velha em memória.
4. Se atualizou a senha do job separadamente, reverta-a também.

## Alternativa sem essa janela de risco
Se nenhum erro for aceitável, use **dois usuários**: crie um segundo com as mesmas permissões, aponte o secret para ele e reinicie uma réplica por vez. Como as duas credenciais valem ao mesmo tempo, nenhuma conexão falha por causa da senha. Desative o usuário antigo só depois de migrar também o job.

Isso exige que o nome do usuário seja configurável e que você revise permissões e donos das tabelas. Se você troca a senha com frequência, recomendo esse caminho.
