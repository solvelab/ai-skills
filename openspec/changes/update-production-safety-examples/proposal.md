# Change: Corrigir os exemplos de skill que podem prejudicar um sistema em produção

## Why

A auditoria de 2026-12-22 no Opus 5.6 (issue #408) achou seis lugares em que o exemplo de uma skill contradiz a regra de segurança da
própria skill. O exemplo é o que se copia, então é ele que vai para produção. Os seis foram reproduzidos em 2026-12-22, no commit
`7b9966f`, com os blocos extraídos do markdown:

- `k8s-tune-resources` (P1): o rollback publicado, executado em cada repositório da lista, reverteu e enviou o último commit de outra pessoa
  no repositório em que a execução não tinha mudado nada; e foi recusado onde alguém enviou um commit depois da execução.
- `fivem-fallback` (P2): `POST` com resposta 500 foi enviado 10 vezes, sem espera e sem chave de idempotência; num serviço mudo, a chamada
  durou 50 s.
- `backend-resilience` (P3): com 200 chamadas simultâneas e o Consul fora, a referência fez de 80 a 200 requisições, e o fail-TTL é fixo.
- `backend-resilience` contra `observability` (P4): uma manda a readiness "refletir" o estado degradado, a outra a mantém verde.
- `log-event-collector` (P5): a seção exige offset em bytes com `open("rb")` e, linhas depois, manda abrir como texto.
- `log-event-collector` (P6): o offset passa da linha antes do envio, então um evento cujo envio falhou nunca mais é lido.

A reprodução achou mais defeitos do mesmo tipo nos mesmos fluxos, incluídos com o acordo de quem revisou o plano: o trecho de cache negativo de
`backend-resilience/SKILL.md` esconde um serviço saudável (design.md, D4 e D5), e a chave constante `"server_started"` de
`log-event-collector` descarta o evento do segundo boot (D9).

## What Changes

- `k8s-tune-resources`: o laço grava repositório e id do commit antes do push, num arquivo por execução; o rollback lê esse arquivo, reverte
  só esses commits, por id, sobre a ponta atual da branch, e respeita `DRY_RUN`.
- `fivem-fallback`: o cliente HTTP repete só leituras, ou escritas com `Idempotency-Key`; no máximo 3 tentativas, com espera sorteada e
  prazo total de 8 s. Quem chama continua recebendo a falha.
- `backend-resilience`: a referência do Consul ganha single-flight por chave, com o resultado compartilhado, e fail-TTL sorteado; o trecho de
  `SKILL.md` segue a mesma forma; a readiness passa a dizer o mesmo que `observability`.
- `observability`: a definição de readiness diz que só falha quando a dependência não tem fallback.
- `log-event-collector`: leitura em bytes e decodificação por linha; o offset salvo só passa de linhas resolvidas; um evento recusado várias
  vezes vai para um arquivo à parte, com uma linha de log e um contador, em vez de travar a fila; o arquivo de log anterior é terminado
  antes de passar ao próximo; a chave de `server_started` leva o arquivo e o offset, como as outras.
- `skills-catalog`: MODIFIED **Backend reference code keeps the promises its text makes**; ADDED **An example that acts on a running system
  keeps the safety rule its skill states**.

## Deliberately not done

- `skills/fivem-fallback/SKILL.md:152`, a referência a um laço que não existe mais (R5): pertence à issue #415.
- As travas que já existem, como o dry run, ficam como estão.
- Os outros achados das mesmas skills: pertencem ao item do código de referência.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: MODIFIED **Backend reference code keeps the promises its text makes** (inclui `log-event-collector`, single-flight,
  readiness e reenvio); ADDED **An example that acts on a running system keeps the safety rule its skill states** (rollback e escrita repetida).

## Impact

- `skills/k8s-tune-resources/SKILL.md`, `skills/fivem-fallback/SKILL.md`, `skills/fivem-fallback/references/http-client-retry.md`,
  `skills/backend-resilience/SKILL.md`, `skills/backend-resilience/references/consul-kv-negative-cache.md`,
  `skills/observability/SKILL.md`, `skills/log-event-collector/SKILL.md`, as cópias geradas e, no arquivamento,
  `openspec/specs/skills-catalog/spec.md`.
- A composição do catálogo não muda.
