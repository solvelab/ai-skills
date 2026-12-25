## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Every local path this change relies on was OPENED and read, not recalled — recorded with
      the commit or timestamp it was read at
      Evidência: lidos em 2026-12-25 na base `5126f55`: `skills/backlog/SKILL.md`, `skills/execute-backlog/` (SKILL.md e as referências citadas), `agents/devils-advocate.md`, `skills/agent-delegation/SKILL.md`, `research/devils-advocate/results-2.md`, `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: leitura dos transcripts locais do Claude Code 2.1.345 a 2.1.358: `grep duration_ms` no resultado de um agente -> `<usage>subagent_tokens: 74286 tool_uses: 7 duration_ms: 63400</usage>`; num agente retomado logo depois, `48375` e depois `277414`, contado desde o primeiro envio.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: não provado, e escrito em `simulation.md`: uma pergunta que muda a entrega, a segunda rodada, uma falha do agente no meio da chamada, o item `local`, o desligar, e uma pergunta aberta que continua aberta depois de uma aprovação.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: `git diff --name-only origin/master...HEAD` só traz os caminhos aprovados no plano e as cópias geradas. Achado fora dela, não tratado: `research/execution-routing/measure.py` sem o preço dos modelos 5.6.

## 2. Protocolo e chamadas

- [x] 2.1 `skills/execute-backlog/references/devils-advocate.md` com D3 a D13
      Evidência: `skills/execute-backlog/references/devils-advocate.md`.
- [x] 2.2 `skills/execute-backlog/SKILL.md` (passos 7, 12, 13 e 14), `references/execution-flow.md` (formato do plano e o que é
      registrado) e `references/validation-matrix.md` (coluna do nível); versão nova
      Evidência: `execute-backlog` 1.25.0.
- [x] 2.3 `skills/backlog/SKILL.md` (passo 9 e o refino); versão nova
      Evidência: `backlog` 1.17.0.
- [x] 2.4 `claude/global/personal-rules.md`: uma regra, com link para o protocolo
      Evidência: um item na seção *Grounding*.
- [x] 2.5 `docs/en/SETUP.md`: a chamada na descrição dos dois comandos; cópias geradas por `generate.sh`
      Evidência: `generate.sh` de novo, sem diferença.

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: `claude -p "/ai-skills-workflow:execute-backlog 1" --plugin-dir <cópia de plugins/workflow>` -> `Questioned (plan): 1 questions, 0 changed, 0 answered, 1 open, 17 s`; com o agente retirado -> `Not questioned (plan): agent not available`. Condições e texto medido em `simulation.md`.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: chamadas que tinham de acontecer: 3/3 (rascunho, plano, resultado); agente ausente, em silêncio e com aviso: 1/1; linhas no pull request, no comentário e no relatório: 3/3; esforço informado: 1/3.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: em B, o protocolo foi lido depois da chamada do plano, duas chamadas saíram sem esforço e uma pergunta aberta virou `answered` com um "Approved as written". O texto foi corrigido depois. A repetição do turno do plano cumpriu 4 de 5 pontos: o protocolo foi lido só em parte antes da chamada (`simulation.md`).

## 4. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: `python3 scripts/validate-skills.py` -> `skills checked: 41   findings: 0`; `skills-ref` e a checagem de cabeçalho do `ci.yml` passaram.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: `check-prose-locale.py --prose en` no protocolo -> `findings: 0`; a frase "sem o do contra" é citação.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: nenhuma descrição mudou.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: o protocolo aponta para `agent-delegation`, para o agente e para *Findings during the run*; as duas skills e a regra pessoal apontam para o protocolo.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown
      Evidência: `check-identifier-locale.py --diff` -> `findings: 0`.

## 5. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate update-backlog-rite-with-devils-advocate --strict` -> `Change 'update-backlog-rite-with-devils-advocate' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add . --list` -> `Found 41 skills`, igual a `ls skills | wc -l`.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `docs/en/SETUP.md`, na descrição dos dois comandos.
- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
      Evidência: #455 no master em `716040e`, publicado na v3.30.0.
