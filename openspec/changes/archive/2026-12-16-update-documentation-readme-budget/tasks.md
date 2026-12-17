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

      Read on 2026-12-16 in `solvelab/ai-skills` at commit `58cbfe1`:
      - `skills/documentation/SKILL.md` — 385 lines, `metadata.version: 4.1.0`; sections *README*,
        *One fact, one document*, *Organization is checkable too*
      - `skills/documentation/references/check-doc-structure.py` — 539 lines;
        `INDEX_REQUIRED_ABOVE_LINES = 100`, `LONG_SECTION_LINES = 80`, `SELFTEST_CASES`, `selftest()`
      - `skills/documentation/references/information-architecture.md` — 549 lines; R1 source, Index table
      - `skills/documentation/references/templates.md` (568 lines), `references/examples.md` (481 lines) —
        README skeleton and the OrderFlow README
      - `openspec/specs/skills-catalog/spec.md` — requirement *Project documentation layout has a
        canonical home*, lines 2919-3001
      - `README.md` — 1256 lines
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      - `openspec --version` -> `1.6.0`
      - `openspec new change update-documentation-readme-budget --schema skills-rite` -> `Schema: skills-rite`
      - `wc -l README.md` -> `1256 README.md`
      - `gh api repos/<r>/readme -H 'Accept: application/vnd.github.raw' | wc -l` on 2026-12-16 ->
        `vercel/next.js 50`, `pallets/flask 53`, `anthropics/claude-code 72`, `kubernetes/kubernetes 100`,
        `cli/cli 122`, `Fission-AI/OpenSpec 248`, `astral-sh/uv 326`, `fastapi/fastapi 534`,
        `junegunn/fzf 1157` — the nine figures of issue #397, re-measured and equal
      - `python3 skills/documentation/references/check-doc-structure.py --selftest` at `58cbfe1` ->
        `selftest: 10/10 injected defects detected; clean document silent`
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Gap: the 25 READMEs of the maintainer's other repositories (270 to 1,111 lines) are quoted from
      issue #397 and were not re-measured here; the list of repositories is not in the issue. The
      `plugin validate` step of CI runs in the pull request and is read there, not assumed.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Follow-ups, not performed: shortening this repository's `README.md` is issue #398; the docstring
      of `skills/documentation/references/check-doc-layout.py` still names the page rules "R1-R7" and
      is outside the files this run touches.

## 2. The rule and its check

- [x] 2.1 `README_MAX_LINES = 200` beside `INDEX_REQUIRED_ABOVE_LINES` in `check-doc-structure.py`
- [x] 2.2 R8 cases added to the self-test first (just under, at, just over, mirror), and `--selftest`
      fails on them before the rule exists

      `python3 check-doc-structure.py --selftest` with the cases and no rule -> `KeyError: 'R8'`, exit 1
- [x] 2.3 R8 implemented: a README over the budget names its longest sections and their owner

      `python3 check-doc-structure.py --selftest` -> `selftest: 12/12 injected defects detected; 3/3
      boundary cases silent; clean document silent`, exit 0
- [x] 2.4 `information-architecture.md` carries R8 with its measured source and verdict

## 3. The skill text

- [x] 3.1 `SKILL.md` *README*: the closed list, the owner of everything else, the budget and the mirror
- [x] 3.2 `templates.md` README skeleton and `examples.md` worked example name the list and the budget
- [x] 3.3 `metadata.version` of `documentation` bumped: `4.1.0` -> `4.2.0`, minor because R8 reproves READMEs
      that passed
- [x] 3.4 `bash generate.sh` run, `git diff --exit-code` clean on the wrappers

      `bash generate.sh` -> 7 wrapper files changed under `claude/`, `cursor/` and `plugins/docs/`,
      committed with the change; `bash generate.sh` again -> `git diff --exit-code` exit 0

## 4. Simulation & Field Proof (MANDATORY)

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

      The consumer's path: the script run as documented on a repository's tree and on a mirror.
      - `python3 check-doc-structure.py --rules R8 .` on this repository -> `README.md: [R8] 1256 lines;
        the README budget is 200. Longest sections: '🔧 Global Personal Rules (optional, Claude Code
        only)' 311 lines -> no slot in the map ...; '📦 Skills Available' 229 lines -> ...; '📐
        Spec-Driven Rite (OpenSpec)' 161 lines -> ...` and `findings: 1 in 1029 file(s)`
      - `python3 check-doc-structure.py --rules R8 <scratch>` on a 221-line `README.pt-BR.md` ->
        `'Instalação' 92 lines -> docs/pt-BR/SETUP.md; 'Arquitetura' 72 lines ->
        docs/pt-BR/ARCHITECTURE.md; 'Implantação' 52 lines -> docs/pt-BR/OPERATIONS.md`, exit 1
      - `python3 check-doc-structure.py skills/documentation` -> `findings: 0 in 4 file(s)`
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Had to fire and did: 12/12 injected cases (`--selftest`), 2/2 of them R8 (README, mirror),
        each also naming its owner; 1/1 this repository's README; 1/1 the scratch mirror.
      - Had to stay silent and did: 3/3 boundary cases (199 lines, 200 lines, a 201-line non-README);
        1/1 clean document; 7/7 other `README.md` files of this repository, all under 200 lines.
      - Mutants of the rule, each killed by `--selftest`: 5/5 (`<=` to `<`, budget + 1, tree fixed to
        `en`, owner lookup disabled, any file treated as a README).
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nothing escaped. Behaved as designed but worth naming: on this repository the three longest
      sections have no slot in the map — a skill catalog and the maintainer's personal rules are
      pages to declare, which is what the finding says; the owner lookup is by heading words only.

## 5. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

      Only `metadata.version` moved in `skills/documentation/SKILL.md`;
      `python3 scripts/validate-skills.py` -> `skills checked: 41   findings: 0`
- [x] Q.2 All touched skill content in English (catalog locale)

      The new sections of `SKILL.md`, `information-architecture.md`, `templates.md`, `examples.md` and
      the script's comments are English. The Portuguese words in `README_SECTION_OWNERS` are heading
      values matched in a mirror README, not identifiers.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

      Description untouched by this change.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

      The budget's source is written once, in `information-architecture.md` R8; `SKILL.md` and
      `templates.md` link it. The ownership of each fact stays in *One fact, one document*; the new
      README table points at the same owners and does not restate their shapes.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

      New identifiers: `README_MAX_LINES`, `README_NAME`, `README_SECTIONS_NAMED`,
      `README_SECTION_OWNERS`, `readme_tree`, `owner_of`, `check_readme_budget`,
      `SELFTEST_FILE_NAMES`, `SELFTEST_MESSAGES`, `SELFTEST_SILENT`, all English.

## 6. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate update-documentation-readme-budget --strict` ->
      `Change 'update-documentation-readme-budget' is valid`; `bash scripts/validate-rite.sh` ->
      `rite gate OK`
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      No skill added, renamed or removed: `python3 scripts/validate-skills.py` -> `skills checked: 41`,
      the same count as before the change.
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Composition and install forms are unchanged; the rule text changed in the same commit as the
      detector. This repository's README is over the new budget, and cutting it is issue #398.
- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
