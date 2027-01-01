## 1. Evidence & Sources (MANDATORY)

- [ ] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
- [ ] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
- [ ] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
- [ ] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

## 2. Script e hook

- [x] 2.1 `skills/execute-backlog/references/quality-gate.py`: mínimo, decisão e linha (D2, D5, D6), com `--selftest`
- [x] 2.2 `claude/global/hooks/quality-rite.py` (D16, D17), com `--selftest`
- [x] 2.3 `.github/workflows/ci.yml`: os dois selftests como passos bloqueantes
- [x] 2.4 Replay, sem custo, dos `gh pr create` dos transcripts locais, só com contagens no registro: silêncio fora de um branch `backlog/`; dentro dele,
      quantos foram negados e quantos passaram com mensagem; e, pondo a linha no corpo dos negados, todos passam
      Evidência: 2332 comandos com pull request, 1464 de um branch `backlog/` pelo próprio comando: 1221 negados, 243 com mensagem. Com a linha no corpo:
      1197 tentados, 1194 em silêncio, 3 com mensagem, 0 negados. Outros 20000 comandos: 2 não silenciosos, os dois abrem pull request por outro caminho.

## 3. Protocolo, passos e configuração

- [x] 3.1 `skills/execute-backlog/references/quality-gate.md` (D3 a D15, D18)
- [x] 3.2 `skills/execute-backlog/SKILL.md`, passos 7, 11, 12, 13, 14 e 15; versão nova
- [x] 3.3 `validation-matrix.md`, `execution-flow.md` e `spec-rite.md` do `execute-backlog`
- [x] 3.4 `skills/backlog/references/backlog-config.md`: a chave; versão nova de `backlog`
- [x] 3.5 `docs/en/SETUP.md`, `docs/en/OPERATIONS.md` e `docs/en/SKILLS.md`; cópias geradas por `generate.sh`

## 4. Simulation & Field Proof (MANDATORY)

- [ ] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
- [ ] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
- [ ] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

## 5. Quality Gates (MANDATORY)

- [ ] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
- [ ] Q.2 All touched skill content in English (catalog locale)
- [ ] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
- [ ] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
- [ ] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

## 6. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
