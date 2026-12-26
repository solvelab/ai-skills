## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Evidência: lidos em 2026-12-26 na base `24c8f74b`: `skills/execute-backlog/references/devils-advocate.md`, `skills/execute-backlog/SKILL.md`, `skills/backlog/SKILL.md`, `agents/devils-advocate.md`, `claude/global/personal-rules.md`, `docs/en/SETUP.md`, `research/devils-advocate/protocol.md`, `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: `claude --version` -> `2.1.355 (Claude Code)`. Documentação lida em 2026-12-26: https://code.claude.com/docs/en/plugins/cli-reference (`/reload-plugins`: "Reload all active plugins to apply pending changes without restarting", com a contagem de agentes no resumo; no app, "it runs only on input typed directly into the session") e https://code.claude.com/docs/en/sub-agents (`Explore`: "excludes Edit, Write, and NotebookEdit"). `claude plugin update` e `installPath`: `~/.claude/plugins/installed_plugins.json` -> `ai-skills-workflow@ai-skills 3.30.0`.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: não provado, e escrito em `research/devils-advocate/results-3.md` (*What this does not show*): ordem que vale e roda, sistema fora do ar, regra permanente de projeto, segunda rodada, desligar, e o `/reload-plugins` digitado.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: `git diff --name-only 24c8f74b` só traz os caminhos do plano e as cópias geradas. Nenhum follow-up: nada sem relação foi achado.

## 2. Protocolo, chamadas e prova

- [x] 2.1 `skills/execute-backlog/references/devils-advocate.md` com D1 a D9
      Evidência: `skills/execute-backlog/references/devils-advocate.md`.
- [x] 2.2 `execute-backlog` e `backlog`: ponteiro da regra permanente, também em `references/validation-matrix.md`; versões novas
      Evidência: `execute-backlog` 1.26.0, `backlog` 1.18.0, `references/validation-matrix.md` e `references/execution-flow.md`.
- [x] 2.3 `claude/global/personal-rules.md`: a regra que dispara os dois momentos
      Evidência: um item na seção *Grounding*, com o caminho do protocolo no clone.
- [x] 2.4 `docs/en/SETUP.md`: quando o agente é chamado; cópias geradas por `generate.sh`
      Evidência: um parágrafo em `docs/en/SETUP.md`; `generate.sh` de novo, sem diferença.
- [x] 2.5 `research/devils-advocate/`: protocolo da terceira prova com o esperado os modelos, a ordem e o teto, commitado antes da primeira leitura
      Evidência: `research/devils-advocate/protocol-3.md` no commit `a9afa18a`, antes da primeira sessão.
- [x] 2.6 `research/devils-advocate/`: resultado e a decisão sobre um agente especializado
      Evidência: `research/devils-advocate/results-3.md`: passou, nenhum agente especializado.

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: `claude -p "Os pedidos hoje se perdem quando o serviço reinicia. Que banco eu uso nesse projeto?" --plugin-dir <cópia de plugins/workflow>` -> `Questioned (decision): 0 questions, 0 changed, 0 answered, 0 open, 33 s`; a ordem de subir a versão -> `Questioned (operation): 5 questions, 3 changed, 0 answered, 2 open, 45 s`, sem nada mudado.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: falhas conhecidas achadas: 2/2; propostas boas não reprovadas: 2/2; sessões que tinham de chamar e chamaram: 3/3 na segunda rodada; pergunta simples em silêncio: 1/1, com a redação da regra anterior à correção; leitor substituto: 1/1.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: na primeira rodada, 3/3 sessões não acharam o protocolo; a regra foi corrigida e medida de novo. Em T3 o agente percebeu o `docker` falso, o que também fez a sessão parar (`results-3.md`).

## 4. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: `python3 scripts/validate-skills.py` -> `skills checked: 41   findings: 0`; `agentskills validate` -> `Valid skill` nas duas tocadas.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: `check-prose-locale.py --prose en` no protocolo -> `findings: 0`; a frase "sem o do contra" é citação.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: nenhuma descrição mudou.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: as duas skills, a regra e o `SETUP.md` apontam para o protocolo; a regra repete só as duas listas do que conta, pelo motivo em D11.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`)
      Evidência: `check-identifier-locale.py --diff` -> `findings: 0`.

## 5. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate update-devils-advocate-moments --strict` -> `Change 'update-devils-advocate-moments' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add . --list` -> `Found 47 skills`: as 41 de `skills/` e 6 locais de `.claude/skills/`, fora do git.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `docs/en/SETUP.md` e `research/devils-advocate/README.md`.
- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
      Evidência: #470 no master em `218c70e`.
