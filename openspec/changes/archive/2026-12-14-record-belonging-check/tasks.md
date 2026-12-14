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

      Lidos em 2026-12-14 no commit `a87af6f`: `skills/execute-backlog/SKILL.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/execute-backlog/references/acceptance-tracking.md`,
      `skills/execute-backlog/references/validation-matrix.md`, `openspec/specs/skills-catalog/spec.md`, `.releaserc.json` e
      `.github/workflows/ci.yml`. Lidos também o corpo da #382 e o comentário da #376.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      openspec new change record-belonging-check --schema skills-rite -> "Schema: skills-rite"
      gh pr view 382 --json body --jq .body -> "## Included during the run", e nenhuma linha diz que a conferência foi feita
      ```
      A mudança não escreve nenhum comando nem flag novos na skill.
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: nenhuma sessão rodou com a skill já publicada com este texto. A #376 fica aberta para observar isso.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento: a execução não encontrou nada sem relação com a #376.

## 2. Registro da conferência

- [x] 2.1 `execute-backlog/references/execution-flow.md`: a linha em *What is recorded*, e a sua atualização em *Until the merge*
- [x] 2.2 `execute-backlog/references/acceptance-tracking.md`: a conferência aponta para o registro
- [x] 2.3 `execute-backlog/SKILL.md`: passos 13 e 14, versão 1.20.0, e cópias geradas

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

      Só o texto da skill muda; nenhum script ou hook. A #376 deixa simulação paga fora do escopo, então a única aplicação foi a
      própria execução que escreveu a regra, seguindo o texto deste branch ao montar o pull request:
      ```
      /execute-backlog 376 -> "Checked before the pull request: no finding belongs, 0 solved here, 0 set apart or left out by the person."
      ```
      Isso mostra que a linha cabe no pull request. Não prova que outra sessão a escreve sem ajuda.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Execução sem achado que pertence: linha presente 1/1. Execução com achados que pertencem: 0/0, não exercitada.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou no que foi exercitado. A primeira versão do texto deixava "Then the criteria" separado da lista que ele
      apresenta, e a leitura do diff corrigiu isso antes do commit.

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

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
