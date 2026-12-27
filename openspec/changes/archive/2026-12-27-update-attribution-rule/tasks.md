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
      Evidência: lidos em 2026-12-27 no commit `bcd3ad39`: `claude/global/personal-rules.md`, `skills/conventional-commit/SKILL.md`, `claude/global/hooks/board-rite.py`, `.github/workflows/ci.yml`, `docs/en/OPERATIONS.md`, `docs/en/SETUP.md` (*Global personal rules*).
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded
      Evidência: `curl https://json.schemastore.org/claude-code-settings.json` (chave `attribution`) -> `"commit": ... "Empty string hides commit attribution"`, `"pr": ... "Empty string hides pull request attribution"`, `"sessionUrl": ... "Defaults to true; set to false to omit the link"`. `openspec --version` -> `1.6.0`. `gh --version` -> `gh version 2.106.0`. `python3 --version` -> `Python 3.14.5`. Claude Code `2.1.355` na simulação.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute
      Evidência: não provado: a linha `@` do `CLAUDE.md` no Windows apontando para um caminho do WSL; o guia por isso fala só de um clone no Windows. A página de configurações da documentação não foi lida; a chave vem do esquema publicado.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)
      Evidência: nenhum follow-up. Durante a execução, o texto e o hook foram escritos antes de a change existir; ela foi validada estrita antes do primeiro commit.

## 2. Regra, hook e guias

- [x] 2.1 `skills/conventional-commit/SKILL.md` e `claude/global/personal-rules.md`: tudo o que é publicado, e o projeto que
      exige a declaração
- [x] 2.2 `claude/global/hooks/attribution-rite.py` com negação, aviso, dispensa e `--selftest`
- [x] 2.3 `.github/workflows/ci.yml`: o selftest como passo bloqueante
- [x] 2.4 `docs/en/OPERATIONS.md`, `docs/en/SETUP.md` e `docs/en/SKILLS.md`; cópias geradas com `generate.sh`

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

- [x] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded (or: this change touches no runtime artifact)
      Evidência: `claude -p "... git commit -F m.txt ... git commit -F c.txt" --settings <hook>`, num repositório descartável -> `PreToolUse:Bash hook error: ATTRIBUTION-RITE: denied, the text to publish carries an AI signature: "Co-Authored-By: Claude <noreply@anthropic.com>" in m.txt`; o segundo -> `[master (root-commit) 97482d7] feat: explica o Claude Code`.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
      Evidência: `attribution-rite.py --selftest` -> `62 decisions`: 29/29 negações, 20/20 silêncios, e 13/13 avisos, dispensas e entradas inválidas. Sessão real: 1/1 negado, 1/1 permitido. Replay de 64342 comandos reais: 8 negados, 8/8 com assinatura de verdade.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did
      Evidência: o primeiro replay achou um falso alarme (`git log --grep=` com a assinatura) e avisos para script que nada publicava; os dois foram corrigidos e fixados no selftest. Escapam por desenho, e estão no docstring: texto montado na execução, commit já feito, navegador, ferramenta MCP e sessão sem o hook.

## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
      Evidência: só `metadata.version` (1.3.4 -> 1.4.0) e a descrição mudaram; `validate-skills.py` abaixo.
- [x] Q.2 All touched skill content in English (catalog locale)
      Evidência: `check-prose-locale.py --prose en` na skill, em `OPERATIONS.md` e em `SETUP.md` -> `findings: 0`.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
      Evidência: a descrição mantém os gatilhos e o limite "Do NOT use"; mudou só a frase da proibição.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
      Evidência: a lista fica em `conventional-commit`; a regra pessoal, `OPERATIONS.md` e o hook apontam para ela.
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown
      Evidência: nomes novos em inglês: `attribution-rite.py`, `ATTRIBUTION_RITE_MODE`.

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green
      Evidência: `openspec validate update-attribution-rule --strict` -> `Change 'update-attribution-rule' is valid`.
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
      Evidência: `npx skills add . --list` -> `Found 41 skills`.
- [x] V.3 README / docs updated where the change alters catalog composition or usage
      Evidência: `OPERATIONS.md` (sétimo hook e fiação), `SETUP.md` (chave e Windows) e `SKILLS.md`.
- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
      Evidência: PR #473 mergeado em 2026-12-27 (`004ff696`), e a change arquivada em branch e PR próprios.
