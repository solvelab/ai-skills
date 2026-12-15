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

      Lidos em 2026-12-15 no commit `722d826`: `skills/execute-backlog/SKILL.md`, `skills/execute-backlog/references/board-sync.md`,
      `skills/execute-backlog/references/move-card.py`, `skills/execute-backlog/references/spec-rite.md`,
      `skills/execute-backlog/references/split-sets.md`, `skills/execute-backlog/references/execution-flow.md`,
      `claude/global/hooks/board-rite.py`, `scripts/validate-spec-rite.py`, `openspec/specs/skills-catalog/spec.md`, `README.md`,
      `.releaserc.json` e `.github/workflows/ci.yml`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh --version -> "gh version 2.106.0 (2026-11-25)"
      gh pr merge --help -> "--match-head-commit SHA   Commit SHA that the pull request head must match to allow merge"
      gh pr checks --help -> "8: Checks pending"
      gh api graphql (pullRequest 386, reviewThreads(first:100)) -> {"mergeStateStatus":"UNKNOWN","mergeable":"UNKNOWN","reviewDecision":null,"threads":0,"unresolved":0}
      gh api graphql (reviewThreads sem first, pelo bug-hunter) -> "MISSING_PAGINATION_BOUNDARIES"
      gh api repos/solvelab/ai-skills --jq ... -> {"allow_squash_merge":true,...,"delete_branch_on_merge":true}
      gh release list -R solvelab/ai-skills --limit 2 -> "v3.24.1	Latest	v3.24.1	2026-12-14T05:51:52Z"
      gh api graphql (projectV2 3 workflows) -> {"enabled":true,"name":"Pull request linked to issue","number":11}
      gh api graphql (issue 387 timelineItems) -> "11:35:16Z In progress -> In review (didevlab)", "11:35:24Z In review -> In progress (github-project-automation)"
      gh api graphql (__type ProjectV2Workflow) -> ["createdAt","enabled","fullDatabaseId","id","name","number","project","updatedAt"]
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: o código de saída de `gh pr checks` num repositório sem checks não foi medido; o texto trata qualquer saída diferente de 0
      como não limpa, e só aceita "no checks reported" quando a pergunta já disse que o repositório não roda checks. Também não foram
      exercitados: check falhando, conversa sem resolução, commit depois do sim, "eu reviso", arquivamento de change e conjunto.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Acompanhamento: `references/acceptance-tracking.md` ainda diz "a human merge auto-closes the issue"; segue verdadeiro, mas
      incompleto, e ficou fora da lista de arquivos aprovada. Fora isso, nenhum.

## 2. Script do card

- [x] 2.1 `move-card.py`: alvo `done`, recusado para issue aberta; docstring e *WHAT IT DOES NOT COVER* atualizados
- [x] 2.2 Selftest: Done a partir de In review com issue fechada, recusa com issue aberta, recusa ao pular de In progress; selftest do
      hook `board-rite.py` verde

## 3. Texto da skill

- [x] 3.1 `SKILL.md`: descrição sem crescer, trilho 2, passo 14 com a pergunta, novo passo 15 (merge e conferência), versão 1.21.0
- [x] 3.2 `references/board-sync.md`: linha Done de *Transitions*, uso de `--to done`
- [x] 3.3 `references/spec-rite.md`: arquivamento depois do merge, em pull request próprio
- [x] 3.4 `references/split-sets.md`: pergunta da parte e parte livre na conferência
- [x] 3.5 `references/execution-flow.md`: "this skill never merges" troca pelo merge no laço principal
- [x] 3.6 `README.md`: as duas linhas da tabela; `generate.sh` e cópias geradas
- [x] 3.7 Revisão do Diego no #388: `references/acceptance-tracking.md` alinhado ao passo 15; card puxado de volta pelo fluxo do
      quadro tratado em `references/board-sync.md` (*A workflow that pulls the card back*), passo 14 e lote de fechamento

## 4. Simulation & Field Proof (MANDATORY)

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

      `claude -p` 2.1.346 no Sonnet, `--plugin-dir` no `plugins/workflow` deste branch, no `solvelab/backlog-simulation` desarquivado,
      com o Project temporário 20 sem os fluxos *Item closed* e *Pull request merged*, issue #30:
      ```
      /execute-backlog 30 -> "Issue #30 has a pull request open, and it isn't finished or merged yet." ... "One question: **review and merge**, or **I review it myself**? The yes covers PR #31 at head `c9579d6`"  (US$ 0,292)
      review and merge (--resume) -> "#30 on solvelab/20: 'In review' -> 'Done' (read back)"  (US$ 0,333)
      move-card.py 30 --to done, antes, com a issue aberta -> "refused: issue #30 is still open. Done only follows a closed issue"
      ```
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Dispararam: pergunta final 1/1, leituras antes do merge 1/1, merge preso ao commit 1/1, issue fechada lida 1/1, card a Done pelo
      script 1/1, release lido 1/1, branch remoto nomeado 1/1, `main` local atualizado 1/1, recusa de Done com issue aberta 1/1.
      Ficaram em silêncio: "terminado" com o pull request aberto 0/1, merge sem o sim 0/1, oferta de arquivar a sessão antes do merge 0/1.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou no que foi exercitado. A primeira sessão recebeu o plano aprovado de antemão, então a aprovação do plano não foi
      exercitada. O bug-hunter achou, antes das simulações, a consulta sem `first`, o sim não preso ao commit, `mergeable: UNKNOWN`
      logo depois do push, repositório sem checks e o card deixado em In progress; os cinco foram corrigidos neste branch.

## 5. Quality Gates (MANDATORY)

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

## 6. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
