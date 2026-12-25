## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Evidência: lidos em 2026-12-25 na base `eb6ff33`: `claude/global/hooks/ui-design-reminder.py`, `docs/en/OPERATIONS.md`, `docs/en/SETUP.md`, `.claude-plugin/marketplace.json`, `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: `claude plugin details ai-skills@ai-skills` (2.1.355, instalação num `CLAUDE_CONFIG_DIR` temporário) -> `Skills (41) ... ui-design`; a instalação grava `"ai-skills@ai-skills": true` em `enabledPlugins`.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: não sondado: o carregamento de `ai-skills:ui-design` pela ferramenta Skill numa sessão real com o pacote completo (sessão paga, não autorizada). O nome segue a regra de `docs/en/SETUP.md`, `ai-skills:<skill>`.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: `git diff --name-only origin/master` só traz o hook, `docs/en/OPERATIONS.md` e esta change. Nenhum achado fora disso.

## 2. Hook and docs

- [x] 2.1 Availability rule per plugin, docstring and self-test in `ui-design-reminder.py`
      Evidência: `claude/global/hooks/ui-design-reminder.py`; `--selftest` -> `selftest OK: 58 decisions`.
- [x] 2.2 `docs/en/OPERATIONS.md`: which plugins make the reminder work
      Evidência: parágrafo *The UI design reminder* de `docs/en/OPERATIONS.md`.

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: entry point `python3 claude/global/hooks/ui-design-reminder.py`, payload no stdin, `HOME` e projeto temporários; só o pacote completo -> antes `silent`, depois `ai-skills:ui-design`, segunda escrita `silent`.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: 7/7 casos com o resultado esperado: tinham de avisar 5/5 (só completo, só frontend, os dois, um desligado no projeto em cada sentido), tinham de calar 2/2 (completo desligado no projeto sem outro, nenhum). A regra antiga reprova em 3 verificações do self-test novo.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: nada saiu do esperado.

## 4. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: nenhum `SKILL.md` tocado; `python3 scripts/validate-skills.py` -> sem achados.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: nenhum conteúdo de skill tocado; o texto novo do hook e da doc está em inglês.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: nenhuma descrição mudou.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: nenhuma regra transversal tocada (tabela do design.md).
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`)
      Evidência: `git diff origin/master | check-identifier-locale.py --diff -` -> `findings: 0`; 5 arquivos sem perfil de idioma, revistos à mão.

## 5. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate update-ui-design-reminder-full-bundle --strict` -> `Change 'update-ui-design-reminder-full-bundle' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add . --list` -> `Found 41 skills`, igual a `ls skills | wc -l`.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `docs/en/OPERATIONS.md`; a composição do catálogo não mudou.
- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
      Evidência: #462 no master em `d5b770a`, publicado na v3.30.1.
