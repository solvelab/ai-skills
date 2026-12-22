A ordem é: secret, `ALTER ROLE`, réplica 1, réplica 2. O secret vem primeiro porque a API só o lê ao iniciar, então a troca não afeta as réplicas no ar e encurta a janela de risco.

**Risco:** entre o `ALTER ROLE` e o reinício de cada réplica, qualquer conexão nova com a senha velha falha. Os 10 minutos do pool não são uma folga garantida: o ciclo pode vencer logo após o `ALTER ROLE`, e um pico de carga também pode abrir conexões.

## Antes
1. Escolha um horário longe de 01:45–02:30, com tráfego baixo e tempo para um rollback.
2. Guarde a senha velha em local seguro.
3. Descubra de onde o job lê a senha. Se não for do mesmo secret, planeje atualizar essa fonte também.
4. Confirme se `/health` testa o banco. Se não testar, valide também uma rota que faça uma consulta.
5. Confirme que nenhum deploy ou reinício automático está previsto.

## Troca
Faça os passos 6 a 10 em sequência, sem pausa.

6. Grave a senha nova no secret, **sem reiniciar nada**. Se uma réplica reiniciar agora, ela não conecta.
7. Mude a senha no banco imediatamente. No `psql`, prefira `\password nome_do_usuario`, que executa o `ALTER ROLE` sem expor a senha em texto puro no histórico.
8. Reinicie **somente a réplica 1**.
9. Espere a réplica 1 responder 200 em `/health` e consultar o banco. Se falhar, **não reinicie a réplica 2**: faça o rollback.
10. Reinicie a réplica 2 e faça a mesma validação.

## Depois
11. Se o job usa outra fonte de senha, atualize-a antes de 01:45 e teste a conexão.
12. Acompanhe os erros de autenticação por mais de 10 minutos e confira a próxima execução do job.

## Rollback
1. Volte a senha velha no secret.
2. Volte a senha velha no banco, com `\password` ou `ALTER ROLE`.
3. Reinicie, uma por vez, **somente as réplicas que iniciaram com a senha nova**, esperando `/health` 200 entre elas.
4. Se a fonte de senha do job foi alterada, reverta-a também.

## Alternativa mais segura
Se não puder haver nenhum erro, recomendo usar **dois usuários**: crie um segundo com as mesmas permissões, aponte o secret para ele, reinicie uma réplica por vez, migre o job e só então desative o antigo. As duas credenciais funcionam durante a troca, o que elimina a janela de risco. Isso exige que o nome do usuário também seja configurável e que você confira permissões e donos dos objetos.
