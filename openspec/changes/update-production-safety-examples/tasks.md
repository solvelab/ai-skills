## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em `7b9966f` (2026-12-22): `skills/k8s-tune-resources/SKILL.md`, `skills/fivem-fallback/SKILL.md` e
      `skills/fivem-fallback/references/http-client-retry.md`, `skills/backend-resilience/SKILL.md` e
      `skills/backend-resilience/references/consul-kv-negative-cache.md`, `skills/observability/SKILL.md` (linhas 100 a 193),
      `skills/log-event-collector/SKILL.md`, `research/opus-5-6-audit/findings.json` (P1 a P6, R5), `.github/workflows/ci.yml` e
      `openspec/specs/skills-catalog/spec.md` (requisito dos exemplos de backend).

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Os blocos foram extraídos do markdown e executados antes de qualquer edição, com scripts fora do repositório.

      ```
      python3 rollback.py <repo>   -> nochange  before='someone else: last commit' after='Revert "someone else: last commit"'
      lua http.lua <referência>    -> POST 500 always   requests=10  waits={}
                                      POST silent       requests=10  took=50000 ms
      python consul.py <repo>      -> closed port, run 1: requests=200   run 2: requests=81   run 3: requests=80
      python snippet.py <repo>     -> healthy, same item: calls 1 answered 1 /200
      python3 old_tail.py <repo>   -> scan 1: backend=down lines_read=3 offset=9 delivered=[]
                                      scan 2: backend=up lines_read=0 offset=9 delivered=[]
      python3 server_started.py    -> constant key: first boot sent=True second boot sent=False
      ```

      Versões: `python --version` -> 3.11.18 e 3.14.5; `lua5.4 -v` -> 5.4.9; `git --version` -> 2.47.3; httpx 0.28.1, structlog 26.1.0.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Sem prova: um cluster e um remoto reais (o rollback rodou em repositórios locais), e um servidor FiveM real com o cliente novo (rodou
      com funções do runtime substituídas; a prova anterior no servidor era do cliente antigo, e a skill diz isso). Também não se sabe se o
      `json.decode` do FXServer lança erro num 5xx com corpo que não é JSON; se lançar, a falha chega como status 0 aos 5 s, sem repetir escrita.

- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      R5 fica para a issue #415, sem edição. Além dos seis achados, entraram os defeitos do mesmo fluxo que a reprodução e a revisão
      mostraram, listados no pull request. Nenhum outro achado sem relação ficou para depois.

## 2. Exemplos corrigidos

- [x] 2.1 `k8s-tune-resources`: registro do commit antes do push e rollback por id

- [x] 2.2 `fivem-fallback`: escrita enviada uma vez, espera sorteada e prazo total; texto de `SKILL.md` coerente

- [x] 2.3 `backend-resilience`: single-flight e fail-TTL sorteado na referência do Consul e no trecho de `SKILL.md`

- [x] 2.4 Readiness igual em `backend-resilience` e `observability`

- [x] 2.5 `log-event-collector`: leitura em bytes, offset só depois do evento resolvido, evento recusado, troca de arquivo

- [x] 2.6 Versões das cinco skills e cópias geradas

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)

      ```
      python3 rollback.py <repo>  -> nochange  before='someone else: last commit' after='someone else: last commit'
                                     changed REVERTED / later REVERTED / conflict REVERT_FAIL / rejected NOT_ON_REMOTE
                                     later commit kept: True
      lua5.4 http.lua <ref>       -> POST 500 always  requests=1   POST silent  requests=1  took= 5000 ms
                                     GET silent       requests=2   result=0     took= 8000 ms
      python consul.py <repo>     -> closed port, run 1..5: requests=1 own_fallback=200/200
                                     healthy: requests=1 live_value=200/200
                                     fail-TTL over 1000 keys: min=12.0s max=18.0s
      python snippet.py <repo>    -> healthy, same item: calls 1 answered 200 /200
      python3 collector.py <repo> -> dispatch fails, restart: delivered ['ev1', 'ev2']
                                     killed between accept and save: delivered ['ev1', 'ev1', 'ev2'], distinct keys 2
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Rollback: 2/2 commits que podiam ser revertidos foram, por id; 3/3 repositórios que não podiam mudar ficaram iguais (sem mudança,
      conflito, push recusado); 6/6 execuções sem `DRY_RUN=0` explícito não enviaram nada. Cliente FiveM: 5/5 escritas sem chave válida
      enviadas uma vez; 3/3 com chave repetiram; 5/5 respostas 200 com corpo incomum não repetiram. Consul: 1 requisição em
      9/9 rajadas de 200. Coletor: 18/18 casos; repetição só no caso da morte entre aceite e gravação, 1 vez, com a mesma chave. Escape
      conhecido: arquivo truncado que reusa o nome, sem o horário na chave, perde o segundo boot, como o texto avisa (1/1).

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      A primeira versão corrigida passou em todos os casos e ainda tinha defeitos que a revisão adversarial mostrou: sem `DRY_RUN` definido o
      laço enviava; o rollback colado no shell da execução herdava `DRY_RUN=0`; uma queda respondida com 500 separava eventos bons depois de
      cinco varreduras; um arquivo apagado durante a espera fazia pular os do meio; 199 de 200 chamadas recebiam `None` por um erro que não era
      de transporte. Todos corrigidos e com caso próprio nos scripts.

## 4. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

- [x] Q.2 All touched skill content in English (catalog locale)

- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).

## 5. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green

- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
