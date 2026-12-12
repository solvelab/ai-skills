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

      Lidos em 2026-12-12 no commit `4385aec`: `claude/global/hooks/locale-stop-gate.py`,
      `skills/claude-statusline/references/statusline.sh`, `README.md` e `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Observado por inotify no `.git` de um repositório com três arquivos de stat sujo, git 2.47.3:
      ```
      git diff HEAD -> cria index.lock
      GIT_OPTIONAL_LOCKS=0 git diff HEAD -> cria index.lock
      git -c diff.autoRefreshIndex=false diff HEAD -> não cria
      git status --porcelain -> cria index.lock
      GIT_OPTIONAL_LOCKS=0 git status --porcelain -> não cria
      ```
      Documentação da status line: "If a new update triggers while your script is still running, Claude Code cancels the
      in-flight script".

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não provado: que a status line tenha criado um dos locks órfãos relatados na issue. O que está provado é que ela criava o
      lock e que pode ser cancelada no meio. Não medido: um workspace em 9p com carga.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Pular diretórios ocultos é a #265. Um lock órfão que já existe continua sendo removido à mão.

## 2. Hook e status line

- [x] 2.1 `claude/global/hooks/locale-stop-gate.py`: `diff.autoRefreshIndex=false` em `GIT_PIN`; docstring sem o limite
- [x] 2.2 `--selftest`: git morto no meio da medição, com arquivos de stat sujo
- [x] 2.3 `skills/claude-statusline/references/statusline.sh`: `GIT_OPTIONAL_LOCKS=0`; versão da skill
- [x] 2.4 `README.md`: o limite do `index.lock` sai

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

      O hook e a status line foram executados pelo caminho real, com payload no stdin:
      ```
      locale-stop-gate.py, git morto no meio da medição, código antigo -> .git/index.lock sobra no repositório
      locale-stop-gate.py, git morto no meio da medição, este branch   -> sem lock, índice igual
      statusline.sh publicada hoje -> cria index.lock ; este branch -> não cria
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Casos do selftest: 64/64 decisões iguais às de antes, e 2/2 casos novos de git morto.
      - Mutante com o `GIT_PIN` antigo: 1/1 reprovado pelo caso novo.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      A primeira versão do caso novo passava também no código antigo, porque o filtro já agia no `git add` da preparação. Foi
      corrigida antes do commit.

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

      `README.md` deixa de declarar o limite do `index.lock`; composição do catálogo inalterada.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #299 (`7f27263`): `openspec archive update-stop-gate-index-safety --yes` ->
      `skills-catalog: update` / `Totals: + 0, ~ 2, - 0, → 0` / arquivada como `2026-12-12-update-stop-gate-index-safety`.
