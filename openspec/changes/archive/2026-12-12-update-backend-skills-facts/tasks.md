## 1. Evidence & Sources (MANDATORY)

<!-- Always the FIRST group: probe before you write. Record the COMMAND and a fragment of its
     RAW OUTPUT, never a conclusion — a row a reviewer can re-run in two seconds is the only kind
     worth writing. A claim with no evidence is a guess: drop the claim, or go get the evidence.
     Doctrine: the verify-before-claiming skill.

     Shape each box owes, gated by scripts/validate-rite-evidence.py once ticked:
       E.1  a repo-relative path AND the commit sha or date it was read at
       E.2  at least one `command` -> a fragment of its output
       E.3  names the gap, or states explicitly that there is none
       E.4  lists a follow-up, or states explicitly that there is none
     The gate cannot tell a real output from an invented one — that is still the reviewer's job. -->

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at

      Lidos em 2026-12-12 no commit `0bb83a7`: `skills/observability/SKILL.md`, `skills/python-rest-api/SKILL.md`,
      `skills/python-rest-api/references/fastapi-envelope.md`,
      `skills/backend-resilience/references/consul-kv-negative-cache.md`, `skills/api-resilience-testing/SKILL.md`,
      `skills/api-resilience-testing/references/negative-test-catalog.md`, `scripts/selftest-validate-skills.py`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      `back.py` extrai os blocos `python` das skills, monta o serviço e faz 21 verificações:
      ```
      back.py <skills da master>, py3.12, fastapi 0.168.0 -> FAIL unknown route: (404, False)
      back.py <skills da master>, py3.12, fastapi 0.168.0 -> FAIL v1 series: False ; FAIL html page: 'raised JSONDecodeError'
      back.py <skills da master> -> RESULT 7/21 (6/21 no Python 3.11), igual em fastapi 0.141.1 e 0.168.0
      corpo com 1000 colchetes, serviço sem handler -> 500 em 3.12 e 3.14 ; 400 em 3.11
      ```
      Pacotes: `sqlalchemy 2.0.51` e `2.1.10`, `httpx 0.28.1` e `0.29.0`, `prometheus-client 0.26.0`, `structlog 26.1.0`.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: um Consul real e um Postgres real. As respostas do Consul foram injetadas no cliente, e o `DataError` foi
      levantado na rota.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Nenhum follow-up. O selftest entrou no escopo da issue porque a nova data da `observability` o quebrava.

## 2. Skills e selftest

- [x] 2.1 `skills/observability/SKILL.md`: rótulo com prefixo, exceção contada, id no 500
- [x] 2.2 `skills/python-rest-api/`: handler do Starlette, import de `settings`, 400 por tipo, limites
- [x] 2.3 `skills/backend-resilience/references/consul-kv-negative-cache.md`: corpo inesperado cai no fallback
- [x] 2.4 `skills/api-resilience-testing/`: linha do corpo aninhado por versão do Python
- [x] 2.5 `scripts/selftest-validate-skills.py`: data da probe achada por padrão
- [x] 2.6 Wrappers regenerados com `generate.sh`

## 3. Simulation & Field Proof (MANDATORY)

<!-- Second-to-last but one: proof that the artifact was RUN, before the quality review discusses it.
     Reading, probing, uniform frontmatter and a green strict validation can all hold while the
     artifact was never executed once — measured on 2026-08-26 (issue #95), where a green selftest
     and a green CI still shipped two defects that only an end-to-end run surfaced.

     Exercise the artifact through the path its USER takes — the hook fired by the harness, the CLI
     invoked as documented, the skill loaded in a session — and record what you OBSERVED, never what
     you expected. Breaking it on purpose afterwards is a different job: the bug-hunter skill.
     The doctrine behind "observed, not recalled" is verify-before-claiming.

     Shape each box owes, gated by scripts/validate-rite-evidence.py once ticked:
       S.1  an `entry point` -> a fragment of the OBSERVED output; or an explicit statement that the
            change touches no runtime artifact
       S.2  the case matrix as counts (n/n): what had to fire and did, what had to stay silent and
            did, which known escapes stayed silent
       S.3  names what escaped or misbehaved, or states explicitly that nothing did
     The gate cannot tell a real observation from an invented one — that is still the reviewer's job. -->

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)

      Duas provas. A primeira executa os blocos corrigidos:
      ```
      back.py <skills deste branch> -> RESULT 21/21 nas seis combinações de Python 3.11/3.12/3.14 e fastapi 0.141.1/0.168.0
      ```
      A segunda carrega a skill numa sessão: `claude -p` (Opus 5.5) recebeu o pedido de métricas para uma API com `/api/v1` e
      `/api/v2`, e o serviço gerado foi executado e teve `/metrics` lido:
      ```
      separa v1 de v2: skill da master -> 0/3 ; skill corrigida -> 3/3 ; sem skill -> 0/3
      id da requisição no 500: skill da master -> 1/3 ; skill corrigida -> 3/3 ; sem skill -> 0/3
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Blocos executados: 126/126 verificações passam com as skills corrigidas; na `master`, 40/126.
      - Serviços gerados: 3/3 com a skill corrigida nos dois critérios.
      - Selftest do validador: 28/28 classes de defeito.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      A `python-rest-api` não mostrou diferença numa sessão: o próprio modelo corrigiu o handler errado nas três APIs que gerou.
      Para ela a prova é só a execução dos blocos.

## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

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
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx -y skills add <worktree> --list` -> `Found 40 skills`.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      README não descreve esses exemplos; nada a mudar.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #285 (`e4a66b9`): `openspec archive update-backend-skills-facts --yes` ->
      `skills-catalog: update` / `Totals: + 1, ~ 0, - 0, → 0` / arquivada como `2026-12-12-update-backend-skills-facts`.
