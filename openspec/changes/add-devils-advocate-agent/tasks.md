## 1. Evidence & Sources (MANDATORY)

- [ ] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
- [ ] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
- [ ] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
- [ ] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

## 2. Agente

- [x] 2.1 `agents/devils-advocate.md` com cabeçalho, *When to invoke*, método, contrato das duas rodadas e o que não devolver
      Evidência: `validate-agents.py`: 4 agentes, 0 achados.
- [x] 2.2 `generate.sh`: `devils-advocate` no grupo `workflow`; cópias geradas
      Evidência: `generate.sh` duas vezes, sem diferença.
- [x] 2.3 `docs/en/ARCHITECTURE.md`: árvore e razão da admissão pelos três testes
      Evidência: entrada em *Agents*, com link para a prova.

## 3. Prova em entregas reais

- [x] 3.1 `research/devils-advocate/protocol.md` com casos, gabarito, correção, regra de aprovação e teto de gasto, commitado
      antes da primeira sessão paga
      Evidência: commit `4694541`, antes da primeira sessão.
- [x] 3.2 Conferência sem custo de que a sessão isolada carrega o agente publicado
      Evidência: sessão contra servidor local: agente carregado, caminho de fora recusado, nenhuma regra do usuário.
- [x] 3.3 Seis leituras corrigidas contra o gabarito, com custo; `results.md` e `README.md`
      Evidência: `results.md`: 1 de 3, não passou, US$ 2,57.
- [x] 3.4 Primeira prova não passou: texto do agente corrigido por uma regra geral e pacote com aviso do que foi retirado
      Evidência: commit `b0d89cc`.
- [x] 3.5 `protocol-2.md` com seis entregas novas, commitado antes da primeira sessão paga da segunda prova
      Evidência: commit `b0d89cc`, antes da primeira sessão da segunda prova.
- [x] 3.6 Segunda prova: seis leituras e três extras corrigidas, com custo, em `results-2.md`
      Evidência: `results-2.md`: 3 de 3, nenhum caso bom recusado, US$ 2,75 com os três extras; num deles o agente não foi chamado.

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

## 6. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
