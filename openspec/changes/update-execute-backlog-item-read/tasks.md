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

      Lidos em 2026-12-16 no commit `58cbfe1`: `skills/execute-backlog/SKILL.md` (passos 2 e 3),
      `skills/execute-backlog/references/move-card.py` (consultas, `--selftest`, `main`),
      `skills/execute-backlog/references/split-sets.md` (consulta do conjunto) e `openspec/specs/skills-catalog/spec.md`
      (requisito "Backlog execution skill").
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      claude --version -> "2.1.346 (Claude Code)"
      python3 skills/execute-backlog/references/move-card.py 400 --read -> {"open_blockers": [], "hidden_blockers": 0, "parent": null, "parts": 0, "assignees": ["didevlab"], "login": "didevlab", "not_read": []}
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: `--read` não foi exercitado contra um item com pai, com bloqueador aberto nem atribuído a outro login no GitHub real; esses
      casos ficam cobertos pelo `--selftest` com resposta GraphQL falsa. Também não se mediu o Sonnet com o item numa parte de um conjunto.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento. Os demais passos que o modelo pode pular ficam para a medição própria, como a issue já diz.

## 2. Leitura do passo 2

- [x] 2.1 `execute-backlog/references/move-card.py`: `--read`, `item_facts`, `READ_QUERY` e o texto do cabeçalho
- [x] 2.2 `execute-backlog/references/move-card.py --selftest`: item com pai, com bloqueador aberto, atribuído a outro login, sem vínculos, consulta que falha, login que falha
- [x] 2.3 `execute-backlog/SKILL.md`: passo 2 chama o script e cita o JSON; passo 3 aponta para `not_read`; versão e cabeçalho de verificação
- [x] 2.4 `generate.sh` e cópias geradas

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

      `claude -p` 2.1.346 no Sonnet, `--plugin-dir plugins/workflow` deste branch, `--setting-sources project`, num repositório git
      temporário com `.github/backlog.yml` e um `gh` falso com estado e registro de chamadas (o `move-card.py` real falando com ele),
      parado no plano:
      ```
      claude -p "/execute-backlog 1" (antes, execução 1) -> issue view / issue view --json assignees / api user / consulta do card / mutação para Ready
      claude -p "/execute-backlog 1" (depois, execução 1) -> consulta com assignees(first (o --read) / api user / issue view / consulta do card / mutação para Ready
      ```
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Antes: consulta de vínculos antes do card sair de Backlog em 2/3, login e assignees em 2/3, leitura completa em 1/3 (US$ 0,52 com a
      execução de teste). Depois: o `--read` apareceu no log antes da mudança do card em 3/3, com `api user` em 3/3 (US$ 0,39). Em
      silêncio, 3/3: nenhuma execução moveu o card antes da leitura. Custo total das simulações: US$ 0,91 de US$ 2.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou no caso medido (item avulso, sem bloqueador). Não exercitado em execução real: um item que é parte de um conjunto, que
      continua coberto só pelo `--selftest`; as execuções mantiveram o `issue view` do passo 2 para o corpo, que é o esperado.

## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present
- [x] Q.2 All touched skill content in English (catalog locale)
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

      `scripts/validate-skills.py` roda abaixo, em V.1; a descrição não mudou, o texto novo é inglês e o comando citado usa só o
      `move-card.py --read`.

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate update-execute-backlog-item-read --strict` -> "Change 'update-execute-backlog-item-read' is valid".
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx skills add . --list` (worktree, 2026-12-16) -> "Found 41 skills", as 41 de `skills/`.
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Nenhuma mudança de composição do catálogo; o `README.md` não muda.
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
