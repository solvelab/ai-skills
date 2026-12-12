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

      Lidos em 2026-12-12 no commit `0bb83a7`: `scripts/validate-rite.sh`, `.github/workflows/ci.yml`, `README.md`
      (Per-machine setup), `skills/openspec/SKILL.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Cada versão foi instalada do npm e rodada sobre esta árvore ou sobre um clone dela, com `HOME` temporário:
      ```
      openspec 2.4.0 update -> D skills/openspec/SKILL.md ; skills/openspec -> ../.agents/skills/openspec
      openspec 2.4.0 init --tools claude -> o mesmo resultado
      openspec 1.6.0 update / init -> skills/openspec continua diretório
      openspec 2.1.0 update -> diretório ; openspec 2.2.0 update -> link
      openspec 2.4.0 update --dry-run -> delete  skills/openspec/SKILL.md  (openclaw)
      openspec 2.4.0 validate --all --strict -> Totals: 0 passed, 4 failed (4 items)
      openspec 1.10.0 validate --all --strict -> Totals: 5 passed, 0 failed ; 1.11.0 -> 4 passed, 1 failed
      skip_specs: true -> 1.6.0 recusa ; 1.7.0 "Change 'a-b' is valid"
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: macOS e Windows. Das versões 1.x entre 1.15.0 e 1.17.0, nenhuma foi rodada.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Follow-up, não feito: o Purpose de `openspec/specs/agents-catalog/spec.md` ainda é o texto provisório do archive, e é
      isso que reprova da 1.11.0 em diante. O README entrou por consequência: ele mandava instalar a versão mais nova.

## 2. Guarda, skill e README

- [x] 2.1 `scripts/validate-rite.sh`: versão lida antes de validar, recusa e casos no `--selftest`
- [x] 2.2 `.github/workflows/ci.yml`: o passo do selftest chama `validate-rite.sh --selftest`
- [x] 2.3 `skills/openspec/SKILL.md`: aviso e seção sobre a 2.x, `metadata.version` 1.1.3
- [x] 2.4 `README.md`: instalação com a versão fixada e o motivo
- [x] 2.5 Wrappers regenerados com `generate.sh`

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

      O gate rodou pelo comando documentado, `bash scripts/validate-rite.sh`, trocando só o PATH:
      ```
      2.4.0 -> ::error::openspec 2.4.0 on PATH is not supported here: this gate was measured with 1.6.0 (1.x). ; rite gate FAILED
      1.6.0 -> Totals: 5 passed, 0 failed (5 items) ; rite gate OK
      nenhum -> Totals: 5 passed, 0 failed (5 items) ; rite gate OK
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - 2/2 binários recusados: 2.4.0 e um que responde `dev`; 0 linhas da validação deles impressas.
      - 2/2 caminhos aceitos: 1.6.0 e nenhum binário.
      - 1/1 aviso de versão diferente: 1.11.0 falha e o gate manda repetir com a 1.6.0.
      - Selftest da guarda: 2/2 versões aceitas, 4/4 recusadas.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Escapa, e está declarado no script: quem roda `openspec update` da 2.x sem passar pelo gate perde a skill do mesmo jeito.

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

      README: instalação fixada na 1.6.0 e aviso sobre a 2.x.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #284 (`fcb7a82`): `openspec archive add-openspec-version-guard --yes` ->
      `skills-catalog: update` / `Totals: + 1, ~ 0, - 0, → 0` / arquivada como `2026-12-12-add-openspec-version-guard`.
