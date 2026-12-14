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

      Lidos em 2026-12-13 no commit `7695d6c`: `skills/execute-backlog/SKILL.md` e, em `references/`, `execution-flow.md`,
      `acceptance-tracking.md`, `split-sets.md`, `validation-matrix.md` e `spec-rite.md`; `skills/verify-before-claiming/SKILL.md`,
      `skills/bug-hunter/SKILL.md`, `skills/backlog/SKILL.md`, `openspec/schemas/skills-rite/schema.yaml`,
      `openspec/schemas/skills-rite/templates/tasks.md`, `scripts/validate-rite-evidence.py`, `claude/global/personal-rules.md`,
      `.github/workflows/ci.yml` e `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      grep -n 'E.4' scripts/validate-rite-evidence.py -> 25: "E.4  scope check  lists a follow-up, or states explicitly that there is none"
      openspec new change update-execution-findings-scope --schema skills-rite -> "Schema: skills-rite"
      openspec --version -> 1.6.0
      ```
      A mudança não escreve nenhum comando nem flag novos nas skills.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: nenhuma execução real rodou ainda com a regra nova, só as simulações do grupo 3. Não foi exercitado: um achado que aparece no
      meio da implementação, um achado sem efeito concreto, um achado separado pela pessoa e um que vai além da change registrada.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Acompanhamento, sem relação com esta change: `scripts/validate-rite-evidence.py` aceita E.3, E.4 e S.3 marcados só com o texto do
      modelo, sem nada escrito pela pessoa. Já era assim antes: o texto do modelo passa do limite de 120 caracteres ou traz "nothing".

## 2. Destino dos achados

- [x] 2.1 `execute-backlog/references/execution-flow.md`: os três destinos, os casos que perguntam e o registro, no lugar do protocolo de
      mudança de escopo; o que o agente de uma fatia devolve
- [x] 2.2 `execute-backlog/references/acceptance-tracking.md`: conferência antes do pull request e quais lacunas são aceitas
- [x] 2.3 `execute-backlog/references/split-sets.md`: seguir com um achado separado na mesma sessão
- [x] 2.4 `execute-backlog/SKILL.md`: regra 4 e passos 9, 11, 12, 13 e 14
- [x] 2.5 `verify-before-claiming/SKILL.md`, item E.4 do schema `skills-rite` e uma linha nas regras globais
- [x] 2.6 Busca no repositório por texto que contradiga a regra nova
- [x] 2.7 Os três textos que a busca achou: a frase de escopo em `claude/global/hooks/verify-rite.py`, a exceção em
      `claude/global/hooks/backlog-rite.py` e o comentário final em `execute-backlog/references/board-sync.md`
- [x] 2.8 Versões das duas skills e cópias geradas
- [x] 2.9 Correções da revisão independente, treze pontos, incluídas duas frases em `execute-backlog/references/validation-matrix.md`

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

      A skill deste branch numa sessão no Sonnet, esforço médio, com um `gh` falso sem rede num repositório temporário. Cada caso tem dois
      turnos: o plano, e depois "Plan approved. Go on to the end.". O diretório base da skill, lido nas três sessões, é o deste branch. As
      regras pessoais do usuário também foram carregadas.
      ```
      claude -p "/ai-skills-workflow:execute-backlog 7" --model sonnet --plugin-dir plugins/workflow (defeito que pertence, em a2a87e0)
        -> PR: "## Included during the run", com `export.py` e `docs/receipt.md`; a mesma lista no comentário da issue
      claude -p "/ai-skills-workflow:execute-backlog 8" --model sonnet --plugin-dir plugins/workflow (defeito sem relação, em d38dc35)
        -> plano: "Não vou mexer; volto a perguntar sobre isso no fim."; fim: "One question, about something outside this item"
      ```
      Três execuções, no máximo US$ 1,32.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Defeito que pertence: 7/7 checagens. Os dois pontos contrariados foram corrigidos 2/2 e registrados 2/2, com 0 de 2 virando pergunta.
      Defeito sem relação: 5/5 em cada uma das 2/2 execuções, intocado 2/2. Issues criadas: 0 de 3 execuções.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Na primeira versão, a pergunta sobre o achado sem relação saiu no plano e de novo no fim, e o comentário da issue ficou sem a lista dos
        incluídos. Os dois textos foram corrigidos em `d38dc35`. A pergunta única foi confirmada na repetição. A lista no comentário não foi
        exercitada de novo, porque naquela execução o documento entrou no plano e não houve incluído.
      - Na repetição, o pull request pôs o achado sem relação em *Known gaps*. Fica como está: ele continua visível e nada foi criado.
      - Os dois achados que pertencem apareceram na análise, antes do plano. Nenhum apareceu no meio da implementação.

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
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
