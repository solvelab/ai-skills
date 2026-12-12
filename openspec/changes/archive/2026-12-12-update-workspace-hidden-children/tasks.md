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

      Lidos em 2026-12-12 no commit `a6e244e`: `claude/global/hooks/backlog-rite.py`,
      `claude/global/hooks/locale-stop-gate.py`, `skills/backlog/SKILL.md`, `skills/backlog/references/backlog-config.md`,
      `README.md` e `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Filhos com `.git` na `~` desta máquina:
      ```
      ls -d ~/*/.git ~/.[!.]*/.git -> ai-skills, bisclip-worker, .oh-my-zsh
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Nada ficou sem medir no escopo da issue; nenhuma lacuna conhecida.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Nenhum acompanhamento necessário.

## 2. Hooks e skill backlog

- [x] 2.1 `backlog-rite.py` e `locale-stop-gate.py`: `child_repos` pula nomes ocultos; docstrings e KNOWN LIMIT
- [x] 2.2 Selftest dos dois hooks: filho oculto e diretório de trabalho oculto
- [x] 2.3 `skills/backlog/SKILL.md` e `references/backlog-config.md`: a mesma definição; versão
- [x] 2.4 `README.md`: ocultos ficam de fora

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

      Os dois hooks rodaram com payload no stdin:
      ```
      locale-stop-gate.py, pasta com um clone oculto sujo, antes -> {"decision": "block", ...}
      locale-stop-gate.py, pasta com um clone oculto sujo, agora -> sem saída
      os dois hooks na ~ e na raiz do workspace do mantis -> nenhum cita .oh-my-zsh ; os 5 repositórios visíveis continuam
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Casos novos: 4/4, dois por hook.
      - Mutante sem o filtro: 2/2 reprovados.
      - `child_repos` nos dois hooks: corpo idêntico, 1/1.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou na simulação.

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

      `README.md` diz que os ocultos ficam de fora; composição do catálogo inalterada.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #305 (`267cbe9`): `openspec archive update-workspace-hidden-children --yes` ->
      `skills-catalog: update` / `Totals: + 0, ~ 2, - 0, → 0` / arquivada como `2026-12-12-update-workspace-hidden-children`.
