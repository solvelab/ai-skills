## Context

Lido em 2026-12-22 no commit `7b9966f`. Cada defeito foi reproduzido com o bloco extraído do markdown, antes de qualquer edição. As saídas
estão em `tasks.md`, E.2.

## Goals / Non-Goals

**Goals:** copiar qualquer um desses exemplos não reverte trabalho alheio, não repete uma escrita e não esconde uma falha nem um evento.

**Non-Goals:** R5 e os demais achados das mesmas skills; novas travas além das que as skills já pedem.

## Decisions

- **D1 — O registro do commit é gravado antes do push, e o rollback confere se ele chegou.** Gravar depois perde o caso em que o push chega e
  a resposta não. Gravado antes, o rollback pergunta ao remoto (`git merge-base --is-ancestor`) e pula o que não chegou. Um arquivo por
  execução, só acrescentado, porque o `run.log` é truncado a cada execução e uma segunda passada apagaria o registro da primeira.
- **D2 — O rollback parte da ponta atual da branch.** Reverter sobre o clone antigo é recusado quando alguém enviou um commit depois. Um
  conflito aborta e aparece como `REVERT_FAIL`; nada é forçado. Rodar duas vezes não reverte a reversão.
- **D3 — No cliente FiveM, escrita é tudo o que não é `GET` ou `HEAD`.** `backend-resilience` aceita repetir `PUT` e `DELETE`, que o HTTP
  define como idempotentes. O critério da issue é mais estrito, e um backend de jogo nem sempre honra essa definição; a chave resolve os
  dois casos. A skill diz que é mais estrita de propósito, para não virar outra contradição. O prazo total é 8 s, abaixo dos 10 s em que o callback NUI da mesma skill desiste. A espera usa a mesma forma do laço de boot.
- **D4 — No Consul, quem chega durante a consulta espera o resultado dela.** Devolver o fallback na hora esconde um Consul saudável: a cada
  30 s, quando o cache vence, quem chega junto recebe o valor padrão. Medido no trecho equivalente de `SKILL.md`, com o serviço saudável:
  de 200 chamadas simultâneas, 1 recebeu o preço e 199 receberam `None`. O custo: com o serviço fora, quem chega durante a
  consulta espera um timeout, uma vez por fail-TTL. Um lock comum não serve, porque um 404 não vai para o cache e as 200 chamadas virariam 200 consultas em fila.
- **D5 — O cache negativo guarda o prazo, não o fallback.** Hoje ele guarda o fallback da primeira chamada e o devolve a outra que pediu
  um padrão diferente. No trecho de `SKILL.md` o prazo é um só para todos os itens, contra a regra escrita logo abaixo ("Key the cache per
  dependency-key"): um item fora derruba os outros. Os dois passam a ser por chave.
- **D6 — Readiness: `observability` é a casa.** Verde enquanto os fallbacks respondem; falha só quando uma dependência necessária não tem
  fallback. O endpoint detalhado diz o que está degradado.
- **D7 — No coletor, o offset salvo é o do evento mais antigo ainda não resolvido.** Uma lista de pendências à parte seria um segundo estado
  para manter coerente; o log em disco já é o buffer, como a seção *Backpressure* diz. Resolvido é: aceito, sem evento, ou recusado e
  separado. Backend fora do ar segura a fila sem limite de tempo. Um evento recusado pelo conteúdo (400, 413, 422) é gravado num arquivo à parte,
  com a linha crua e um contador no log, e a fila anda; sem isso ele seria repetido para sempre. Um 500 é ambíguo, queda do banco ou um
  evento que quebra o backend: segura por dez minutos antes de separar. A primeira versão contava cinco varreduras, e a revisão mostrou
  que uma queda de segundos separava eventos bons. A queda entre o aceite e a gravação do
  estado reenvia um evento com a mesma `event_key`, e quem o descarta é o backend.
- **D8 — O arquivo anterior é terminado antes do próximo.** "Pegar o mais novo a cada poll" abandona o que ficou sem enviar quando o servidor
  reinicia, que é o caso que o critério descreve. A ordem é a dos arquivos por mtime, um de cada vez.
- **D9 — `server_started` usa a mesma chave dos outros eventos.** Medido com o conjunto de vistos publicado: com a chave constante, o segundo
  boot não é enviado. A linha já tem arquivo e offset, que mudam a cada boot e não mudam numa releitura; a exceção some, sem código novo.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| Retry só do que é seguro repetir, jitter, prazo total | `backend-resilience` | já é a casa; `fivem-fallback` mostra a mecânica em Lua e aponta para ela |
| Cache negativo e single-flight | `backend-resilience` (`SKILL.md` e a referência do Consul) | já é a casa |
| Liveness, readiness e degradado | `observability` | já é a casa; `backend-resilience` passa a apontar para ela |
| Offset, reenvio e evento recusado | `log-event-collector` | já é a casa |
| Rollback de uma mudança em massa | `k8s-tune-resources` | já é a casa |

## Risks / Trade-offs

- **Um exemplo corrigido quebra de outro jeito.** → Cada um roda extraído do markdown, com os casos em `tasks.md`.
- **Menos repetições no cliente FiveM deixam passar mais falhas curtas.** → Quem chama recebe a falha; uma escrita que precisa sobreviver a
  ela manda a chave.
- **Um evento recusado é separado por engano.** → Vai para um arquivo com a linha crua e um contador, e pode ser reenviado.
- **Mais código nos exemplos.** → Só as linhas que uma regra escrita da própria skill exige.
