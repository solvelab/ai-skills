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

      Lidos em 2026-12-12 no commit `0bb83a7`: `.releaserc.json`, `.github/workflows/ci.yml` (job de release),
      `skills/conventional-commit/SKILL.md`, `openspec/specs/skills-catalog/spec.md` (requisitos de publicação e de grupos).

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      npm ls -> semantic-release@25.0.9 · @semantic-release/commit-analyzer@13.0.1 · conventional-changelog-conventionalcommits@8.0.0
      ```
      Os pacotes são os que o CI instala (`semantic-release@25`, preset `@8`). `node level.mjs <config>` passa 20 mensagens por
      `analyzeCommits` com as opções lidas do próprio `.releaserc.json`:
      ```
      node level.mjs <config da master> -> "✨ feat!: x": minor, expected major ; "🧹 chore(a)!: x": null, expected major
      node level.mjs <config da master> -> 13/20 levels as expected
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: uma publicação real. Só a próxima mudança incompatível na `master` mostra a major saindo do CI.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Follow-up, não feito: nenhum teste do CI exercita `.releaserc.json`; a medição desta change foi feita fora do
      repositório.

## 2. Config de release e texto

- [x] 2.1 `.releaserc.json`: regra `breaking` e `breakingHeaderPattern` nos dois plugins
- [x] 2.2 `skills/conventional-commit/SKILL.md`: as duas condições da promessa, `metadata.version` 1.3.3
- [x] 2.3 `.github/workflows/ci.yml`: comentário do pin do preset
- [x] 2.4 Wrappers regenerados com `generate.sh`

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

      `analyzeCommits` e `generateNotes` com o `.releaserc.json` deste branch, pelo mesmo caminho que o job de release usa:
      ```
      node level.mjs .releaserc.json -> 20/20 levels as expected
      generateNotes("✨ feat(a)!: troca a chave") -> ### ⚠ BREAKING CHANGES / * **a:** troca a chave
      ```
      Na `master`, a mesma nota saía sem a seção de incompatibilidade.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - 10/10 mensagens incompatíveis dão major (3/10 antes): cinco com `!`, cinco com rodapé, com e sem emoji.
      - 10/10 mensagens comuns mantêm o nível (10/10 antes).

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou. O rodapé já funcionava nos tipos sem regra própria (`fix`, `test`), por isso a falha passou despercebida.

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

      README não cita o nível de release; nada a mudar.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #283 (`f5c923c`): `openspec archive fix-breaking-release-level --yes` ->
      `skills-catalog: update` / `Totals: + 1, ~ 0, - 0, → 0` / arquivada como `2026-12-12-fix-breaking-release-level`.
