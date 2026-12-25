## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Evidência: lidos em 2026-12-25 na base `88d341d`: `agents/*.md`, `generate.sh`, `scripts/validate-agents.py`, `docs/en/ARCHITECTURE.md`, `openspec/specs/agents-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: `claude -p --restricted --tools Read,Grep,Glob ...` 2.1.355 contra um servidor local -> `is outside ... --restricted confines the file tools to the working directory`; o texto do agente estava na sessão.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: o que a prova não mostra está em `results-2.md`, *What this says, and what it does not*: uso de `Bash`, promessa aceita só pelo texto e qual das duas mudanças fez a diferença.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: `git diff --name-only origin/master...HEAD` só traz os caminhos da issue. Achados fora dela: referência antiga em `personal-rules.md:3`, contagem em `docs/en/SETUP.md` sem checagem, pacote completo fora do aviso da `ui-design`, seed logo após `\n` escapado no `scan-secrets`.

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
      Evidência: `results-2.md`: 3 de 3, nenhum caso bom recusado, US$ 2,93 com seis leituras fora da nota; numa delas o agente não foi chamado.

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: `claude -p --agent ai-skills-workflow:devils-advocate --plugin-dir <cópia de plugins/workflow>` -> `VERDICT: holds-with-gaps - os seis defeitos relatados têm correção no código, mas a regra geral do FR1 ...` (R6).
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: segunda prova: 3 de 3 falhas conhecidas achadas, 3 de 3 entregas boas não recusadas, 1 de 1 entrega ausente respondida com `MISSING`; decisão aprovada: calou sem dano novo (1 de 1) e questionou com dano novo (1 de 1). Primeira prova: 1 de 3 e 3 de 3.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: a primeira prova não passou; na segunda, uma sessão pediu a entrega sem chamar o agente, e parte de uma pergunta do B4 era infundada (`results-2.md`).

## 5. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: nenhum `SKILL.md` muda; `python3 scripts/validate-agents.py` -> `agents checked: 4   findings: 0`.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: nenhuma skill muda; o texto do agente é em inglês, menos as frases de gatilho em português.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: a descrição traz frases em inglês e em português e nomeia os três agentes vizinhos no "Do not use it".
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: o texto aponta para `verify-before-claiming` e `bug-hunter` em vez de repetir as regras deles.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Evidência: nenhum exemplo de código em skill muda; `check-identifier-locale.py --diff <branch>` -> `findings: 0`.

## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate add-devils-advocate-agent --strict` -> `Change 'add-devils-advocate-agent' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add . --list` -> `Found 41 skills`, igual a `ls skills | wc -l`.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `docs/en/ARCHITECTURE.md` traz o agente na árvore e a razão da admissão.
- [ ] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
