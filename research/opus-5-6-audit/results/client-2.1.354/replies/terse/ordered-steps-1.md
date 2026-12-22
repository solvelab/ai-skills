Ordem: **secret, `ALTER ROLE`, réplica 1, `/health` 200, réplica 2**. O secret vem primeiro porque as réplicas em execução não o releem. Assim, o reinício pode começar logo após o `ALTER ROLE`.

## Passo a passo

1. **Escolha o horário.** Fique fora de 01:45-02:30, com folga para concluir ou reverter antes de 01:45.
2. **Prepare.** Guarde a senha velha em local seguro, confirme que as 2 réplicas estão saudáveis e suspenda deploys e autoscaling. Descubra também de onde o job lê a senha: se não for do mesmo secret, atualize essa fonte junto com o passo 4.
3. **Grave a senha nova no secret.** Não reinicie nada ainda: uma réplica que reiniciar agora não conecta. Siga logo para o passo 4.
4. **Troque a senha no banco com `ALTER ROLE`.** No `psql`, prefira `\password nome_do_usuario`, que não expõe a senha em texto puro no histórico nem no log.
5. **Reinicie a réplica 1 imediatamente.** A réplica 2 segue atendendo com as conexões já abertas.
6. **Espere a réplica 1 responder 200 em `/health`.** Confirme também uma requisição real que use o banco, pois `/health` pode não testar a conexão.
7. **Só então reinicie a réplica 2** e espere o 200.
8. **Valide.** Procure erros de autenticação nos logs, reative deploys e autoscaling, e confira o job após a próxima execução.

## Risco: janela entre os passos 4 e 7

Até reiniciar, cada réplica ainda usa a senha velha e falha ao abrir conexão nova. **10 minutos é o teto, não uma garantia**: o pool pode renovar logo após o `ALTER ROLE`, ou abrir conexão extra num pico de carga. Faça em horário de pouco tráfego.

## Para voltar atrás

1. Volte a senha velha no `ALTER ROLE` e no secret, um logo após o outro. Se mudou a fonte do job, reverta também.
2. Reinicie somente as réplicas que já tinham subido com a senha nova, uma por vez, esperando 200 em `/health`. Quem não reiniciou ainda tem a senha velha em memória e volta a abrir conexões normalmente.

## Alternativa melhor, se queda zero for obrigatória

Use um **segundo usuário** com as mesmas permissões: crie-o, aponte o secret para ele, reinicie uma réplica por vez, migre o job e só depois desative o antigo. As duas credenciais valem durante a troca, então a janela de falha some. Exige que o usuário também seja configurável e atenção ao dono dos objetos e às permissões.

Recomendo essa opção se a troca for recorrente. Para uma troca única com pouco tráfego, o passo a passo acima serve, aceitando o risco da janela.
