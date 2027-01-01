## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Evidência: lidos em 2027-01-01, no commit `6b4293c7`: `skills/execute-backlog/SKILL.md`, `skills/execute-backlog/references/devils-advocate.md`, `skills/execute-backlog/references/move-card.py`,
      `agents/code-quality-reviewer.md`, `skills/code-quality/references/score.py`, `claude/global/hooks/attribution-rite.py` e `claude/global/hooks/board-rite.py`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: `gh pr create --help` -> `-F, --body-file file`, `-H, --head branch`, `-f, --fill`; `claude --version` -> `2.1.355`;
      `openspec --version` -> `1.6.0`.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: o que ninguém provou está em *Open Questions* do `design.md` e em *Não simulado, por decisão* do `simulation.md`: vários repositórios, teto abaixo de `strong`, grupo
      não examinado, o substituto e a pergunta tardia de um revisor ausente.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: entrou o que o plano aprovado lista, mais o que a revisão adversarial, a de qualidade e as simulações provaram. Nenhum follow-up: o `move-card.py` que não acha a configuração
      do workspace a partir de uma árvore ligada é anterior a esta mudança e fica na lista de achados do relatório.

## 2. Script e hook

- [x] 2.1 `skills/execute-backlog/references/quality-gate.py`: mínimo, decisão e linha (D2, D5, D6), com `--selftest`
- [x] 2.2 `claude/global/hooks/quality-rite.py` (D16, D17), com `--selftest`
- [x] 2.3 `.github/workflows/ci.yml`: os dois selftests como passos bloqueantes
- [x] 2.4 Replay, sem custo, dos `gh pr create` dos transcripts locais, só com contagens no registro: silêncio fora de um branch `backlog/`; dentro dele,
      quantos foram negados e quantos passaram com mensagem; e, pondo a linha no corpo dos negados, todos passam
      Evidência, na versão final: 2359 comandos com pull request; 1219 negados, 252 com mensagem, 888 em silêncio (branch que o comando não diz ou de outro nome). Com a linha
      posta no corpo: 1203 tentados, 1188 em silêncio, 3 com mensagem, 12 negados porque a inserção automática não chegou ao corpo negado. Outros 20000 comandos: 20000 em silêncio.

## 3. Protocolo, passos e configuração

- [x] 3.1 `skills/execute-backlog/references/quality-gate.md` (D3 a D15, D18)
- [x] 3.2 `skills/execute-backlog/SKILL.md`, passos 7, 11, 12, 13, 14 e 15; versão nova
- [x] 3.3 `validation-matrix.md`, `execution-flow.md` e `spec-rite.md` do `execute-backlog`
- [x] 3.4 `skills/backlog/references/backlog-config.md`: a chave; versão nova de `backlog`
- [x] 3.5 `docs/en/SETUP.md`, `docs/en/OPERATIONS.md` e `docs/en/SKILLS.md`; cópias geradas por `generate.sh`

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: `claude -p "/ai-skills-workflow:execute-backlog 1"`, com o plugin deste branch e o hook ligado -> plano, aprovação, código, testes, revisor, e o PR com
      `Quality: 100 of 100, minimum 90, 0 serious, passed, 1 reviews, 0 corrected, 0 left, 22 s`. Os outros casos, em `simulation.md`.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: sessões: 7/7 casos como esperado, um deles na repetição. O hook: 1/1 negado numa sessão real; no replay, 1219 negados e 252 com mensagem em 2359 comandos com pull request,
      e 20000/20000 outros comandos em silêncio. `quality-rite.py --selftest` 174/174, `quality-gate.py --selftest` 76/76.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: no caso 1 o relatório não trouxe a última resposta inteira do revisor; na primeira vez do caso 2 a conversa corrigiu a cópia antes do revisor; nos casos 3 e 4 o corpo foi
      montado no mesmo comando e o hook só avisou, o que mudou o texto do passo 13. O resto do que o hook não vê está no docstring dele.

## 5. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: `python3 scripts/validate-skills.py` -> `skills checked: 42   findings: 0`; `agentskills validate` sai 0 nas 42.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: `check-prose-locale.py --prose en` nos textos tocados -> `findings: 0`.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: nenhuma `description` mudou nesta change; `git diff origin/master -- 'skills/*/SKILL.md'` só toca `version`, `compatibility` e o corpo.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: o protocolo está só em `skills/execute-backlog/references/quality-gate.md`; os passos, as três referências, a configuração e os guias apontam para ele.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown
      Evidência: `check-identifier-locale.py` no hook e no script -> nenhum achado, só 12 palavras em aviso; nomes novos conforme o Glossary.

## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate update-execute-backlog-with-quality-gate --strict` -> `Change 'update-execute-backlog-with-quality-gate' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add <clone> --list` -> `Found 42 skills`, o mesmo que `ls skills | wc -l`.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `docs/en/SETUP.md`, `docs/en/OPERATIONS.md` e `docs/en/SKILLS.md` mudaram; a composição do catálogo é a mesma.
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
