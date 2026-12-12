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

      Lidos em 2026-12-12 no commit `eed24d8`: `scripts/validate-skills.py`, `scripts/selftest-validate-skills.py`,
      `.github/workflows/ci.yml`, `openspec/specs/skills-authoring/spec.md` e os blocos `tsx` de `skills/`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Versões lidas do `node_modules` instalado pelo lockfile, as mesmas que as skills declaram:
      ```
      npm ci --ignore-scripts --prefix scripts/tsx-check -> added 136 packages in 3s
      python3 scripts/check-tsx-blocks.py -> blocks checked: 211, blocks completed: 96, expected errors: 5, sibling names: 29, findings: 0
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: se um bloco monta no navegador, o que está atrás de um nome vizinho (`any`) e o que está dentro de um bloco
      `// excerpt`. O docstring do script declara os três. `output_fragment`, corrigido na #278, é exemplo de defeito que o
      typecheck não acusa.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      `sprite-animation`, `react-api-client` e `fivem-nui-react` têm fatos a reconferir e ainda não têm issue. Blocos `ts` e
      `jsx` ficam fora, como a issue pediu.

## 2. Script, dependências e CI

- [x] 2.1 `scripts/check-tsx-blocks.py`: extração, complemento pela tabela, typecheck e `--selftest`
- [x] 2.2 `scripts/tsx-check/`: `package.json`, lockfile, `tsconfig.json` e `completions.json`
- [x] 2.3 `.github/workflows/ci.yml`: cache do npm, instalação, selftest e checagem
- [x] 2.4 `scripts/validate-repo-hygiene.py` e `scripts/validate-rite-evidence.py`: o selftest não copia `node_modules`
- [x] 2.5 `.gitignore` e `README.md`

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

      Exemplos reais quebrados de propósito, um por vez, e restaurados depois:
      ```
      python3 scripts/check-tsx-blocks.py
      hook inexistente      -> error file=skills/r3f-fundamentals/references/useframe-hook.md,line=17::TS2552 ; exit=1
      export inexistente    -> error file=skills/r3f-assets/references/models-other-model-formats.md,line=30::TS2724 ; exit=1
      versão trocada        -> error file=skills/r3f-shaders/SKILL.md,line=18::declares three@0.150 ; exit=1
      sem dependências      -> tsx blocks were not checked ; exit=2
      restaurado            -> findings: 0 ; exit=0
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Catálogo real: 4/4 defeitos acusados, 1/1 execução limpa em silêncio.
      - `--selftest`: 18/18 casos.
      - Skills de antes da #278 (`0bb83a7`) com o mesmo script: 110 achados, 79 deles erros do TypeScript. Hoje: 0.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      O selftest achou uma falha do próprio script: sem importar o fiber, o JSX não conhecia `<mesh>`. Na releitura, a marca de
      bloco só aceitava `tsx` sem atributos, o que pularia em silêncio um bloco com título. As duas foram corrigidas.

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

      Nenhuma skill alterada. `npx -y skills add <worktree> --list` -> `Found 40 skills`.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      `README.md`: árvore de arquivos, tabela de `scripts/`, seção dos gates e comandos locais.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #290 (`b397a76`): `openspec archive add-tsx-block-check --yes` ->
      `skills-authoring: update` / `Totals: + 0, ~ 1, - 0, → 0` / arquivada como `2026-12-12-add-tsx-block-check`.
