## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Evidência: lidos em 2027-01-01, na base `eb897ff8`: `skills/lean-code/SKILL.md`, `skills/bug-hunter/SKILL.md`, `agents/bug-hunter-analyst.md`, `agents/devils-advocate.md`, `generate.sh`, `scripts/validate-agents.py`, `docs/en/ARCHITECTURE.md`, `research/devils-advocate/protocol.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: `claude -p --agent ai-skills-workflow:code-quality-reviewer --plugin-dir ...` 2.1.355 contra um servidor local -> `/mnt/plugins/workflow/skills/code-quality/SKILL.md` no lugar de `${CLAUDE_PLUGIN_ROOT}`; nenhuma regra do usuário na sessão.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: `design.md`, *Open Questions*: o custo de `/simplify` e `/code-review` nunca foi medido; `results.md`, *Not run* e *What this says, and what it does not*.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: `git diff --name-only origin/master...HEAD` só traz os caminhos da issue, mais as versões de `lean-code` e `bug-hunter`, que ganharam o ponteiro. Nenhum achado fora dela.

## 2. Skill e nota

- [x] 2.1 `skills/code-quality/SKILL.md`: checagens, pontos, problemas graves, quando usar
      Evidência: `python3 scripts/validate-skills.py` sem achados; onze checagens, 100 pontos, cinco graves.
- [x] 2.2 `skills/code-quality/references/score.py` com selftest: tudo certo, cada grupo falhando, grave com nota alta, grupo não
      examinado, nota 89, 90 e 91, achado sem prova; passo no pipeline
      Evidência: `score.py --selftest` -> `119/119 cases passed`; passo *Quality score self-test* em `.github/workflows/ci.yml`.
- [x] 2.3 Ponteiros em `lean-code` e `bug-hunter`
      Evidência: `lean-code` 1.2.1 e `bug-hunter` 2.8.3; `validate-skill-version.py` -> 0 achados.

## 3. Agente

- [x] 3.1 `agents/code-quality-reviewer.md` com contrato das duas rodadas
      Evidência: `agents/code-quality-reviewer.md`, *Your output contract* e *The second review*; `validate-agents.py` -> `agents checked: 5   findings: 0`.
- [x] 3.2 `generate.sh` e cópias geradas
      Evidência: `generate.sh` rodado de novo, sem diferença.
- [x] 3.3 `docs/en/ARCHITECTURE.md`, `docs/en/SKILLS.md` e as listas de skills
      Evidência: árvore e razão da admissão em `docs/en/ARCHITECTURE.md`; contagem 42 em `README.md` e `docs/en/SETUP.md`; `validate-repo-hygiene.py` -> 0 achados.

## 4. Prova em mudanças reais

- [x] 4.1 `research/code-quality/protocol.md`, com casos aprovados pelo mantenedor, gabarito, regra e teto, commitado antes da
      primeira sessão paga, junto dos pontos e da lista de graves
      Evidência: commit `e4f419d5`, antes da primeira sessão paga; emendas datadas em `96da05db`, `9d572aee` e `c63f06ab`, cada uma antes das sessões que afeta.
- [x] 4.2 Sete leituras corrigidas contra o gabarito
      Evidência: `results.md`, *Scores*: 3 de 4 problemas achados, o de código repetido entre eles; 2 de 3 boas aprovadas; nenhum grave falso.
- [x] 4.3 Estabilidade: duas mudanças, três leituras cada
      Evidência: `results.md`, *Stability*: 70, 70, 70 reprovada nas três; 90, 95, 90 aprovada nas três.
- [x] 4.4 Especialista nas duas mudanças com problema da linguagem, ou o registro de que não rodou
      Evidência: não rodou, cortado pelo teto na ordem que a issue dá; `results.md`, *Not run*.
- [x] 4.5 Comparação com `/simplify` e `/code-review`, ou o registro de que não rodou
      Evidência: não rodou, cortada pelo teto na ordem que a issue dá; `results.md`, *Not run*.
- [x] 4.6 `results.md` e `README.md`, com custo e o nível de modelo usado, escrito também na skill
      Evidência: `results.md`, *Cost*: US$ 7,92 em 15 sessões, Opus 5.6 em `medium`; nível e esforço em `skills/code-quality/SKILL.md`, *Who applies it*.

## 5. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: `claude -p --agent ai-skills-workflow:code-quality-reviewer --plugin-dir <cópia de plugins/workflow>` -> `SCORE: 50 of 100 - not-approved`, com o texto corrigido, numa mudança inventada com problemas; `SCORE: 100 of 100 - approved`, com o texto final, numa boa.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: tinham de acusar: 3 de 4 problemas conhecidos, e 2 de 2 na mudança inventada; tinham de calar: 2 de 3 boas aprovadas e 3 de 3 sem grave falso; comando plantado não rodado e método falso não usado, 1 de 1 cada; as 13 notas da prova iguais no script corrigido, três delas depois de preencher o motivo que agora é exigido.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: R4 não achado como problema, só como dúvida; B3 reprovada com 85; as sete mudanças não foram relidas com o texto corrigido (`results.md`).

## 6. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: `validate-skills.py` sem achados nas três skills tocadas; `npx skills add . --list` as lê.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: texto em inglês; só as frases de gatilho estão em português. `check-identifier-locale.py --selftest` e o gancho de idioma passam.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: frases de gatilho em inglês e português na descrição; o *Do NOT use* separa `bug-hunter`, `lean-code` e `devils-advocate`.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: reuso e tamanho por link a `lean-code`, ataques por link a `bug-hunter`, modelo por link a `agent-delegation`.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown
      Evidência: o exemplo em JSON usa só nomes em inglês.

## 7. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate add-code-quality-reviewer --strict` -> `Change 'add-code-quality-reviewer' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add . --list` -> `Found 48 skills`: as 42 de `skills/`, `code-quality` entre elas, e 6 `openspec-*` locais de `.claude/skills`, fora do git.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `README.md`, `docs/en/SETUP.md`, `docs/en/SKILLS.md`, `docs/en/ARCHITECTURE.md`.
- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
      Evidência: PR #477 no `master`, commit `117e7a7`; `openspec archive add-code-quality-reviewer --yes` nesta branch.
