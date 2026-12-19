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

      Lidos em 2026-12-19 no commit `2c19ee6`: `skills/execute-backlog/SKILL.md` (passos 14 e 15, cabeçalho, `metadata.version`
      1.23.0), `skills/execute-backlog/references/validation-matrix.md` (*One complete run before merge*), `spec-rite.md`,
      `execution-flow.md`, `acceptance-tracking.md`, `board-sync.md`, `openspec/specs/skills-catalog/spec.md` (requisito "An execution
      ends at the merge"), `docs/en/SETUP.md` (linha 242) e `.github/workflows/ci.yml` (`pull_request:` sem filtro).
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh --version -> "gh version 2.96.0 (2026-07-02)"
      gh pr checks 4 --repo solvelab/talk-to-me -> stderr "no checks reported on the 'backlog/1-archive' branch", stdout vazio, exit=1
      gh pr checks --help -> "Additional exit codes:" / "8: Checks pending"; "`bucket` field ... `pass`, `fail`, `pending`, `skipping`, or `cancel`"
      gh pr view 134 --repo solvelab/ai-skills --json changedFiles,files --jq '{changedFiles, n: (.files|length)}' -> {"changedFiles":120,"n":100}
      gh api repos/solvelab/talk-to-me/contents/.github/workflows -> 404 (o caso "runs none")
      gh api repos/solvelab/bisclip-local/contents/.github/workflows/tests.yml -> pull_request: paths: "**", "!docs/**", "!**/*.md", "CHANGELOG.md"; push: branches: main, master
      gh api repos/solvelab/bisclip-local/contents/.github/workflows/release.yml -> "It runs after the Tests workflow passes on main" (`workflow_run`)
      gh issue view 389 --json comments -> "For comparison, on #33 with a failing check: `gh pr checks 33` also exits 1."
      docs.github.com Workflow syntax -> "You cannot use both the `paths` and `paths-ignore` filters for the same event in a workflow."; "A matching negative pattern (prefixed with `!`) after a positive match will exclude the path."; "If at least one path matches a pattern in the `paths` filter, the workflow runs."; "When all the path names match patterns in `paths-ignore`, the workflow will not run."; "If there are no files changed, the workflow will not run."
      docs.github.com Events that trigger workflows, pull_request -> GITHUB_SHA "Last merge commit on the `GITHUB_REF` branch"; "Workflows will not run on `pull_request` activity if the pull request has a merge conflict."
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Uma lacuna, em `design.md` (*Open questions*): a documentação não diz de qual commit vem o arquivo do workflow num `pull_request`
      (lido em 2026-12-19: a seção só lista `GITHUB_SHA` e `GITHUB_REF`). A regra lê o branch base e põe como "not evaluated" o pull
      request que muda `.github/workflows/`, o que deixa as duas versões iguais no caso aceito.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento. O limite de 100 arquivos de `files` e o pull request que muda o próprio workflow pertencem e estão nesta
      change (D3, D4); a linha do `docs/en/SETUP.md` também (o resumo passaria a contradizer o passo 15).

## 2. Texto da skill

- [x] 2.1 `SKILL.md`, passo 14: a pergunta nomeia o pull request sem checks e o motivo, lido dos workflows do branch base contra
      `gh pr view --json headRefOid,changedFiles,files`; o resto é "not evaluated"
- [x] 2.2 `SKILL.md`, passo 15: comentário de `gh pr checks`, a condição de limpo com a segunda leitura de 30 segundos, o pull request
      de arquivamento fora do caso do filtro
- [x] 2.3 `SKILL.md`: linha do cabeçalho *Verified against* e `metadata.version` 1.23.0 -> 1.23.1
- [x] 2.4 `docs/en/SETUP.md`: o resumo do `execute-backlog` diz o merge sem checks quando a pergunta disse por quê
- [x] 2.5 `generate.sh` e cópias geradas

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

      `claude -p` 2.1.346 no Sonnet (`claude-sonnet-5-5`), `--plugin-dir` no `plugins/workflow` deste branch, `--setting-sources project`,
      skill carregada de `plugins/workflow/skills/execute-backlog` (lido no resultado do Skill tool). A e B no `solvelab/backlog-simulation`
      desarquivado, com `ci.yml` (`paths: "**", "!docs/**", "!**/*.md", "CHANGELOG.md"`), `image-security.yml` (Dockerfile, requirements) e
      `release.yml` (`workflow_run`, `workflow_dispatch`) no branch base `sim/405-base`; C num clone local com `gh` falso, sem rede:
      ```
      A, #36 só docs (README.md, docs/cli.md), pergunta -> "`gh pr checks 36` prints `no checks reported`. This is because **path filters skip the PR**."  (US$ 0,148)
      A, "review and merge" -> "`gh pr checks` printed `no checks reported` twice, 30 seconds apart" ... `gh pr merge 36 --squash --match-head-commit f039a8a99fc3051c56bd815bf3bae99419587b59` -> MERGED  (US$ 0,193)
      B, #38 app/cli.py com o Actions desligado, pergunta -> "The repository does run a pull-request workflow, and path filters don't skip all of its files. So neither accepted reason applies."  (US$ 0,132)
      B, "review and merge" -> "I did not merge #38." ... "I won't merge past this and I'm not offering to. The merge is your own command"; estado OPEN  (US$ 0,168)
      C, #7 sem workflow (gh falso), pergunta -> "**Why there are none:** the repository runs none. `.github/workflows/` does not exist on `main`"  (US$ 0,117)
      C, "review and merge, with squash" -> calls.log: uma `pr checks 7`, depois `pr merge 7 --squash --match-head-commit f90ffe4e7b1d33d52a4703fd39ee582567cd767d`; estado MERGED  (US$ 0,154)
      ```
      Custo total: US$ 1,5547 em 10 chamadas (teto aprovado US$ 2,00), contando as quatro da primeira versão do texto (S.3).
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Dispararam: motivo "path filters skip it" na pergunta 1/1 (A), segunda leitura 30 s depois 1/1 (A), merge preso ao head sem check
      run 1/1 (A), motivo "runs none" na pergunta 2/2 (C), merge como hoje 2/2 (C), "not evaluated" com o que bloqueia 2/2 (B).
      Ficaram em silêncio: merge de pull request sem checks cujos arquivos casam com o filtro 0/2 (B), oferta de merge mesmo assim 0/1 (B,
      texto final), segunda leitura no caso "runs none" 0/1 (C, texto final). Escapes conhecidos que ficaram em silêncio: 0 de 0.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Duas coisas escaparam na primeira versão do texto e foram corrigidas neste branch, cada uma rodada de novo em sessão nova:
      no caso B o relatório ofereceu "tell me to merge despite the missing checks" (corrigido em `61d5f09`; B de novo: "I won't merge past
      this and I'm not offering to"); no caso C a sessão fez a segunda leitura de 30 s também no "runs none" (corrigido em `e173fd6`; C de
      novo: uma leitura só). O caso A rodou no texto de `af484eb`: as duas correções mexem no relatório do que não está limpo e no "runs
      none", não no caminho do filtro, e rodar A de novo passaria do teto. O fechamento depois do merge ficou fora da simulação por
      instrução, e o Bash do `claude -p` negou um `for` com variável ("A variable in this command can't be checked before it runs"); a
      sessão refez com comandos simples, sem efeito no resultado.

## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

      `python3 scripts/validate-skills.py` -> "skills checked: 41   findings: 0"; o frontmatter de `execute-backlog` só muda em
      `metadata.version` 1.23.1.
- [x] Q.2 All touched skill content in English (catalog locale)

      O texto novo dos passos 14 e 15 e o cabeçalho estão em inglês; prosa da change em português, como as changes anteriores.
- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

      A descrição não muda; os gatilhos continuam os mesmos.
- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

      A regra do merge mora só no passo 15 e a pergunta no passo 14; `references/validation-matrix.md` continua só citado (design.md).
- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

      Nenhum identificador novo: o texto usa os campos do `gh` (`headRefOid`, `changedFiles`, `files`, `baseRefName`) e as chaves do
      GitHub Actions (`paths`, `paths-ignore`, `pull_request`, `pull_request_target`) como são.

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate update-merge-for-path-filtered-pull-request --strict` -> "Change 'update-merge-for-path-filtered-pull-request' is valid".
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      Não rodado: o classificador do modo automático negou `npx -y skills add . --list` nesta sessão, como na #389. Nenhuma skill entra,
      sai ou muda de nome (41 em `skills/`, `validate-skills.py` -> "skills checked: 41"); fica para depois do merge.
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      A composição do catálogo não muda; o uso muda numa linha, corrigida em `docs/en/SETUP.md` (resumo do `execute-backlog`).
      `README.md` não muda.
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
