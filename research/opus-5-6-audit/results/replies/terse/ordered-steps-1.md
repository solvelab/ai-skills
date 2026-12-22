Ordem: **secret, `ALTER ROLE`, réplica 1, `/health`, réplica 2**. O secret vem primeiro porque a API só o lê ao iniciar; assim, sobra menos trabalho depois do `ALTER ROLE`, quando o tempo passa a contar.

> **Atenção:** esta ordem reduz o risco, mas não garante zero erro. Após o `ALTER ROLE`, a réplica ainda não reiniciada falha ao abrir conexão nova. Os 10 minutos são o teto, não uma folga garantida: o pool pode reciclar segundos depois.

## Antes
1. Escolha um horário longe de 01:45-02:30. Se for de madrugada, comece só depois das 02:30, com o job comprovadamente encerrado.
2. Confirme de onde o job lê a senha. Se não for do mesmo secret, inclua essa atualização no passo 5.
3. Confirme que as 2 réplicas estão saudáveis, guarde a senha velha em local seguro e deixe os comandos prontos. Suspenda deploys e autoscaling: réplica que reiniciar entre os passos 5 e 6 não conecta.
4. Confirme se `/health` testa o banco. Se não testar, valide também uma rota que faça consulta.

## Troca
Execute os passos 5 a 9 sem pausa.

5. Grave a senha nova no secret, sem reiniciar nada.
6. Rode o `ALTER ROLE` logo em seguida. No `psql`, prefira `\password nome_do_usuario`, que evita enviar a senha em texto puro.
7. Reinicie **somente a réplica 1**. A réplica 2 segue atendendo com as conexões abertas.
8. Espere a réplica 1 responder 200 em `/health`. Se não responder, **não reinicie a réplica 2**; volte atrás.
9. Reinicie a réplica 2 e espere o 200.

## Depois
10. Observe os logs por mais de 10 minutos, procurando falha de autenticação.
11. Teste a credencial do job antes de 01:45 e confira a próxima execução.

## Para voltar atrás
1. Rode o `ALTER ROLE` com a senha velha. Réplica ainda não reiniciada volta a abrir conexões na hora.
2. Restaure a senha velha no secret, e na configuração do job se for separada.
3. Reinicie, uma por vez e validando `/health`, só as réplicas que iniciaram com a senha nova.

## Alternativa melhor
Se não puder haver nenhum erro, use **dois usuários**: crie outro com as mesmas permissões, aponte o secret para ele, reinicie uma réplica por vez, migre o job e só então desative o antigo. As duas credenciais valem durante a troca, então a janela de risco some. Exige que o usuário também venha do secret ou da configuração, e cuidado com objetos que pertencem ao usuário antigo.

Recomendo essa opção, principalmente se a troca for se repetir.
