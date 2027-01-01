## 1. Evidence & Sources (MANDATORY)

- [ ] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
- [ ] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
- [ ] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
- [ ] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

## 2. Skill e nota

- [ ] 2.1 `skills/code-quality/SKILL.md`: checagens, pontos, problemas graves, quando usar
- [ ] 2.2 `skills/code-quality/references/score.py` com selftest: tudo certo, cada grupo falhando, grave com nota alta, grupo não
      examinado, nota 89, 90 e 91, achado sem prova; passo no pipeline
- [ ] 2.3 Ponteiros em `lean-code` e `bug-hunter`

## 3. Agente

- [ ] 3.1 `agents/code-quality-reviewer.md` com contrato das duas rodadas
- [ ] 3.2 `generate.sh` e cópias geradas
- [ ] 3.3 `docs/en/ARCHITECTURE.md`, `docs/en/SKILLS.md` e as listas de skills

## 4. Prova em mudanças reais

- [ ] 4.1 `research/code-quality/protocol.md`, com casos aprovados pelo mantenedor, gabarito, regra e teto, commitado antes da
      primeira sessão paga, junto dos pontos e da lista de graves
- [ ] 4.2 Sete leituras corrigidas contra o gabarito
- [ ] 4.3 Estabilidade: duas mudanças, três leituras cada
- [ ] 4.4 Especialista nas duas mudanças com problema da linguagem
- [ ] 4.5 Comparação com `/simplify` e `/code-review`, ou o registro de que não rodou
- [ ] 4.6 `results.md` e `README.md`, com custo e o nível de modelo usado, escrito também na skill

## 5. Simulation & Field Proof (MANDATORY)

- [ ] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
- [ ] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
- [ ] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

## 6. Quality Gates (MANDATORY)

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

## 7. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
