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

      Lidos em 2026-12-14 no commit `89793cd`: `skills/backlog/SKILL.md`, `skills/backlog/references/check-board.py`,
      `skills/backlog/references/board-standard.json`, `skills/backlog/references/board-readme.md`,
      `skills/backlog/references/backlog-config.md`, `skills/backlog/references/gh-projects.md`,
      `skills/execute-backlog/references/move-card.py`, `.github/workflows/ci.yml`, `README.md` e
      `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Tudo em 2026-12-14, só leitura, com `gh 2.106.0` e `Python 3.14.5`. Filtros por `gh api graphql`, `projectV2.items(query:)`:
      ```
      __type(name:"UpdateProjectV2ViewInput") -> viewId NON_NULL; name, layout, filter, configuration opcionais
      __type(name:"ProjectV2").items.args -> query: "Search query for filtering items"; archivedStates padrão [NOT_ARCHIVED]
      solvelab/3: "status:Done" -> 138; "status:Done reason:completed" -> 134; as 4 restantes -> stateReason NOT_PLANNED
      quadro com 712 fechados: "is:closed -reason:completed" -> 24 = 23 NOT_PLANNED + 1 DUPLICATE; "reason:completed" -> 688
      solvelab/3: "stage:Done" e "foo:bar" (qualificador desconhecido) -> 0 de 142, sem erro; "size:M" -> 48; "has:bogus" -> 142
      quadro só com rascunhos: "is:draft" -> 28 de 28; "is:open" -> 28; "is:issue" -> 28
      fieldValueByName(name:"Status"){name updatedAt createdAt}: updatedAt igual ao último evento de status do histórico, até 2 s, em 6 de 6 cards;
        createdAt anterior a ele em 6 de 6
      duas listas de até 100 cards -> rateLimit.cost 1, cerca de 1 s
      view Delivered em 11 quadros -> TABLE_LAYOUT, "status:Done", ordem Closed DESC, sem agrupamento, 11 de 11
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacunas: (1) nenhum quadro visível tem card de pull request, então `is:open` nele não foi medido; (2) não foi provado se algo além da troca de
      coluna muda o `updatedAt`; (3) gravar só o filtro manter Type, limite e soma, que a API não mostra, depende de uma gravação aprovada e de olhar a
      view na tela; (4) nenhum quadro visível tem o campo Status com outro nome, então o qualificador desse caso só está coberto pelo autoteste e
      pela trava da decisão D2.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento novo.

## 2. Cards parados e Delivered só com o que foi entregue

- [x] 2.1 `board-standard.json`: `stalled_after_days`, o filtro novo de Delivered e `previous_views`
- [x] 2.2 `check-board.py`: leitura dos cards com filtros, as duas listas, a linha das contagens e a trava do filtro não entendido
- [x] 2.3 `check-board.py --apply`: Delivered do padrão anterior corrigida no lugar, gravando só o filtro
- [x] 2.4 Autoteste: 8 e 6 dias, data ausente, fechada fora de Done, coluna renomeada, cards não lidos, mais cards do que os lidos, `board_standard: off`,
      Delivered anterior nas três formas, Delivered mudada por uma pessoa
- [x] 2.5 `SKILL.md` (passos 2 e 9, versão), `board-readme.md`, `backlog-config.md` e `README.md`
- [x] 2.6 Cópias geradas por `generate.sh`
- [ ] 2.7 Filtro de Delivered corrigido nos onze quadros que estão no padrão, um por vez, cada um com a lista aprovada pelo mantenedor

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
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
