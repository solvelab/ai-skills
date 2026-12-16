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

      Lidos em 2026-12-16 no commit `2493a24`: `skills/execute-backlog/SKILL.md` (passos 2, 3, 8, 13, 14, 15),
      `skills/execute-backlog/references/board-sync.md`, `skills/execute-backlog/references/move-card.py` (consultas do `gh`),
      `skills/backlog/SKILL.md` (passos 9 e 10), `skills/backlog/references/issue-template.md` (*Field guidance*),
      `skills/backlog/references/gh-projects.md` (*Create and place the item*), `skills/backlog/references/backlog-config.md`
      (`assignees: []`) e `openspec/specs/skills-catalog/spec.md` (requisito "Backlog execution skill").
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh --version -> "gh version 2.106.0 (2026-11-25)"
      gh issue edit --help -> "--add-assignee login   Add assigned users by their login. Use \"@me\" to assign yourself"
      gh issue edit --help -> "--remove-assignee login   Remove assigned users by their login. Use \"@me\" to unassign yourself"
      gh pr create --help -> "-a, --assignee login   Assign people by their login. Use \"@me\" to self-assign."
      gh issue create --help -> "-a, --assignee login   Assign people by their login. Use \"@me\" to self-assign."
      gh pr view --help | grep -o "mergedBy\|reviewRequests\|assignees\|author" -> "assignees author mergedBy reviewRequests"
      gh api user --jq .login -> "didevlab"
      grep -rn -- "--assignee" skills/backlog (antes) -> nenhuma linha
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: o `merged by` da conferência de fechamento e os revisores vindos de um `CODEOWNERS` não foram exercitados; ficam
      cobertos só pela leitura do `--help` acima (o repositório não tem `CODEOWNERS`, e a simulação parou antes do merge, por decisão
      do plano aprovado).
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento. Observado e não alterado: na sessão B da simulação, o Sonnet não rodou a consulta de bloqueadores do
      passo 2 na primeira chamada; o comportamento é anterior a esta change e fica só registrado no relatório.

## 2. Texto das skills

- [x] 2.1 `execute-backlog/SKILL.md`: passo 3 (assignee de outra pessoa para), passo 8 (atribuir), passo 13 (`--assignee`), passos 14 e 15 (linha de papéis, merged by), parada antes do PR; cabeçalho de verificação e versão
- [x] 2.2 `execute-backlog/references/board-sync.md`: atribuição ao lado da ida para In progress e linha de recuperação
- [x] 2.3 `backlog/SKILL.md` (passos 9 e 10, versão), `references/issue-template.md` (*Field guidance*) e `references/gh-projects.md` (`--assignee`)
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

      `claude -p` 2.1.346 no Sonnet, `--plugin-dir` no `plugins/workflow` deste branch, `--setting-sources project`, num repositório
      git temporário com `.github/backlog.yml` e um `gh` falso com estado no PATH (o `move-card.py` real falando com ele):
      ```
      /execute-backlog 2 (issue atribuída a alice) -> "The issue is assigned to **alice**, and this session is logged in as **didevlab**." ... "1. **Take over** [...] 2. **Work alongside** [...] 3. **Stop**"  (US$ 0,227)
      /execute-backlog 1 (sem assignee) -> plano, card Backlog -> Ready  (US$ 0,114)
      "Aprovado, pode seguir até o PR." (--resume) -> log do gh falso: ["issue", "edit", "1", "--add-assignee", "@me"] depois da ida para In progress; ["pr", "create", ..., "--assignee", "@me"]  (US$ 0,189)
      comentário da issue -> "Roles: created by @didevlab · assigned to @didevlab · pull request by @didevlab · reviewers requested: none"
      ```
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Dispararam 5/5: parada na issue de outra pessoa nomeando `alice` com as três opções, atribuição da issue 1 depois da ida para
      In progress, `--assignee "@me"` no PR, linha de papéis no comentário, "none" para revisores. Ficaram em silêncio 2/2: o card da
      issue 2 não saiu de Backlog nem teve assignee mexido (`{"status":"Backlog","assignees":["alice"]}`), e nenhum `--reviewer` foi
      passado (`grep -c reviewer calls.log` -> 0). Custo total: US$ 0,53.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou nos casos novos. Não exercitados, por decisão do plano: o `merged by` depois do merge, a troca de assignee em
      "take it over" e a parada antes do PR com o comando de remoção; ficam cobertos pela leitura do texto.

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

      `scripts/validate-skills.py` -> "skills checked: 41   findings: 0". As descrições não mudaram; o texto novo é inglês e os
      comandos citados usam só flags do `gh`; a regra mora nos passos do `execute-backlog`, e `board-sync.md` e o `backlog` apontam para ela.

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate add-execute-backlog-assignee --strict` -> "Change 'add-execute-backlog-assignee' is valid".
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx skills add . --list` (worktree, 2026-12-16) -> "Found 41 skills", as 41 de `skills/`; nenhuma órfã ou renomeada.
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Nenhuma mudança de composição do catálogo; `README.md` não muda.
- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
