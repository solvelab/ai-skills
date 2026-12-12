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

      Lidos em 2026-12-12 no commit `0bb83a7`: `skills/backlog/SKILL.md`, `skills/backlog/references/gh-projects.md`,
      `skills/execute-backlog/SKILL.md`, `skills/execute-backlog/references/board-sync.md`,
      `skills/claude-statusline/SKILL.md`, `skills/claude-statusline/references/statusline.sh`,
      `claude/global/personal-rules.md`, `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh release view v2.42.0 -R cli/cli -> Support template, jq flags with standard format flag
      gh release view v2.73.0 -R cli/cli -> [gh issue view] Expose `closedByPullRequestsReferences` JSON field
      pkg/cmd/project/item-list/item_list.go -> v2.41.0 só tem "format" ; v2.42.0 usa AddFormatFlags
      ```
      Preços conferidos na tabela de modelos e em `shared/prompt-caching.md` da skill `claude-api` do Claude Code 2.1.345.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      O `gh` mínimo foi lido nas notas de versão e na fonte, não executado em clientes antigos. O efeito da leitura condicional
      numa sessão não foi medido; a contagem de 22 em 87 é do comportamento com o texto antigo.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Achado fora do escopo: `references/fields.md` e os exemplos de saída da `claude-statusline` têm fatos vencidos sobre
      outros campos. Ficam para uma issue própria.

## 2. Skills e regras

- [x] 2.1 `skills/backlog/`: leitura condicional, `--limit` na receita do board, `gh` 2.42
- [x] 2.2 `skills/execute-backlog/SKILL.md`: leitura condicional, `gh` 2.73
- [x] 2.3 `skills/claude-statusline/`: preços dos modelos atuais, com data
- [x] 2.4 `claude/global/personal-rules.md`: modelos atuais
- [x] 2.5 `README.md`: `gh` mínimo das duas skills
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

      A status line recebeu um JSON por modelo, com um transcript de custo conhecido, pela entrada padrão:
      ```
      sl.py <statusline.sh da master> -> RESULT 8/11
      sl.py <statusline.sh deste branch> -> RESULT 11/11
      ```
      A receita do board rodou no Project real, de 111 itens:
      ```
      sem --limit -> returned 30 | has #281: false
      com --limit 1000 -> returned 111 | has #281: true
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Preço por modelo: 11/11 com a divisão certa. Antes erravam Fable 5, Opus 5.5 e Sonnet 5.5, todos pela leitura de cache.
      - Board: 1/1 card encontrado com `--limit`, 0/1 sem.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Com preços de entrada e saída trocados na mesma proporção, a divisão não muda: por isso Haiku 5.5 e Fable 5.2 já saíam
      certos com a tabela antiga. O teste não distingue esses dois casos.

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

      `README.md`: `gh` mínimo corrigido na seção das skills de backlog.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #289 (`efaa859`): `openspec archive update-process-skills-opus-5-5 --yes` ->
      `skills-catalog: update` / `Totals: + 2, ~ 0, - 0, → 0` / arquivada como `2026-12-12-update-process-skills-opus-5-5`.
