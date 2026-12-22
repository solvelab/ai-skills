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

      Lidos em 2026-12-22 no commit `7b9966f`: `skills/execute-backlog/SKILL.md` e suas referências (`execution-flow.md`,
      `acceptance-tracking.md`, `spec-rite.md`, `split-sets.md`, `board-sync.md`, `validation-matrix.md`), `skills/backlog/SKILL.md` e suas
      referências (`backlog-config.md`, `issue-template.md`, `gh-projects.md`), `skills/code-locale/SKILL.md` e
      `references/glossary-protocol.md`, `skills/conventional-commit/SKILL.md`, `skills/openspec-drivezone/SKILL.md`,
      `openspec/schemas/skills-rite/schema.yaml` e `templates/tasks.md`, `openspec/specs/skills-catalog/spec.md`,
      `research/opus-5-6-audit/findings.json` e `stops.json`, `docs/en/ARCHITECTURE.md`, `docs/en/SETUP.md` e `docs/en/OPERATIONS.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      openspec --version -> 1.6.0 ; gh --version -> "gh version 2.106.0 (2026-11-25)"
      W6: locale-rite.py com "def buscar_usuarios()" em PreToolUse -> "permissionDecision": "deny"; em PostToolUse -> só "additionalContext"
      W6: palavra desconhecida em PreToolUse -> sem saída; em PostToolUse -> "CODE-LOCALE (advisory)"; LOCALE_RITE_MODE=inform em PreToolUse -> sem saída
      W7: git log --no-merges --format=%s, 100 últimos sem release -> 99 com palavras do português, 1 em inglês (#403)
      W1, W2, W3, W4, W5, W8, W9: as duas citações de cada par lidas no commit; as nove valem
      paradas: 43 citações de stops.json procuradas na linha anotada -> 43/43 achadas (40 gate, 3 unneeded)
      descrição de backlog -> 1021 de 1024 caracteres (`scripts/validate-skills.py`, C10)
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Uma lacuna, em `design.md` (*Open questions*): o template `tasks.md` dos repositórios DriveZone não está nesta máquina e não foi lido.
- [ ] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

## 2. Textos das skills

- [ ] 2.1 `execute-backlog`: passo 3 numa mensagem só, refino que aponta para a issue nomeada, regra 8 com o motivo em linha, passo 12
      com o arquivamento fora das lacunas (W1, W2, W3, W9)
- [ ] 2.2 `execute-backlog/references`: `execution-flow.md` (lacunas e refino), `acceptance-tracking.md` (caixa desmentida e critério
      reescrito no portão), `spec-rite.md` (tarefa de arquivamento aberta no pull request)
- [ ] 2.3 `backlog`: refino da issue nomeada, regra 4, duplicata, assistente, oferta no relatório, opção que não existe (W1, W4, W5)
- [ ] 2.4 `backlog/references`: comandos do refino em `gh-projects.md`, tipo sem opção em `issue-template.md`
- [ ] 2.5 `code-locale`: os dois momentos do hook, o termo fora do Glossary durante a execução (W3, W6)
- [ ] 2.6 `conventional-commit`: idioma pelo `git log`, `git commit -F` (W7, W8)
- [ ] 2.7 `openspec-drivezone`, `schema.yaml` e template: arquivamento depois do merge (W9)
- [ ] 2.8 `docs/en`: `ARCHITECTURE.md`, `SETUP.md`, `SKILLS.md`, `OPERATIONS.md`
- [ ] 2.9 `metadata.version` das cinco skills, `generate.sh` e cópias geradas
- [ ] 2.10 As 43 paradas comparadas antes e depois: 40 portões presentes, três perguntas juntadas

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

- [ ] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
- [ ] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
- [ ] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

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

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [ ] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 After the pull request of this change is merged: `openspec archive <id> --yes`, on its own branch
      and pull request. Stays open until then, and is not a gap (`execute-backlog`)
