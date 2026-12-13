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

      Lidos em 2026-12-13 no commit `c7ca701`: `skills/backlog/SKILL.md`, `skills/backlog/references/issue-template.md`,
      `skills/backlog/references/gh-projects.md`, `skills/backlog/references/backlog-config.md`, `skills/execute-backlog/SKILL.md`,
      `skills/execute-backlog/references/move-card.py`, `skills/execute-backlog/references/board-sync.md`,
      `claude/global/hooks/board-rite.py` e `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Num repositório e num quadro temporários da organização, com `gh` 2.106.0:
      ```
      gh issue create --type Nope -> "type "Nope" not found; available types: Task, Bug, Feature", exit 1, e a issue foi criada
      gh issue create --parent 999 -> "resolving --parent reference "999": ...", exit 1, e a issue foi criada
      gh issue create --blocked-by 999 -> "resolving --blocked-by reference "999": ...", exit 1, e a issue foi criada
      gh project item-add (duas vezes, sub-issue já no quadro) -> o mesmo id PVTI_lADODxIkPc4Bvsk5zhRFG_4 nas duas
      gh api orgs/solvelab/issue-types -> Task, Bug, Feature
      gh api orgs/didevlab/issue-types -> "Not Found (HTTP 404)"
      gh issue view 327 --json blockedBy -> "totalCount":1, com a #332 em "CLOSED"
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      - O `gh` anterior à 2.94.0 não foi instalado: a versão mínima das opções vem da issue #327.
      - O ícone "Blocked" do quadro é da interface do GitHub e só uma pessoa confirma. Está em aberto no `design.md`.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamentos, não feitos aqui:
      - Nada diz quem fecha o item pai quando a última parte termina.
      - As visões do quadro são a #328.

## 2. Skills e script

- [x] 2.1 `move-card.py`: consulta separada dos bloqueios, aviso em Ready e In progress, selftest com bloqueio aberto, fechado e nenhum
- [x] 2.2 `execute-backlog` e `board-sync.md`: para e pergunta com bloqueio aberto
- [x] 2.3 `backlog/references/issue-template.md`: resumo, ordem, blocos recolhidos e tabela de nomes por idioma
- [x] 2.4 `backlog/references/gh-projects.md`: comandos de tipo, pai, dependência e conferência
- [x] 2.5 `backlog/SKILL.md`: rascunho, prévia, criação, conferência e relatório
- [x] 2.6 `metadata.version` das skills tocadas e cópias geradas; `code-locale/references/glossary-protocol.md` com o nome único da seção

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

      Sessões reais com o plugin desta branch, no Sonnet 5.5, contra o repositório e o quadro temporários.
      ```
      claude -p "/ai-skills-workflow:backlog quero que a recepção possa cancelar um horário. São três issues..." --plugin-dir plugins/workflow
        -> prévia com as quatro issues e "Nada foi criado no GitHub"
      claude -p "Aprovo como está..." --resume <sessão>
        -> GitHub: 9 pai com 3 sub-issues; 11 e 12 "blocked by [10]"; todas com tipo Feature e 1 card cada
      claude -p "/ai-skills-workflow:execute-backlog 11"
        -> "A issue 11 está bloqueada pela #10 [...] Parei antes de mover o card, criar branch ou editar código."
      claude -p "/ai-skills-workflow:backlog quero que a impressão do dia..." num clone com origin de conta pessoal
        -> "Tipo | vazio | conta pessoal não tem tipos de issue"
      python3 move-card.py 3 --to ready
        -> "'no status' -> 'Ready' (read back)" e "warning: blocked by .../issues/2 "Probe part A"", exit 0
      ```
      Custo total das sessões: US$ 1,34.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Issues criadas com tipo 4/4, com um card só 4/4, partes ligadas ao pai 3/3, bloqueios ligados 2/2. Escritas no GitHub antes do ok 0.
      Item bloqueado parado antes do plano 1/1, com o card em Backlog. Bloqueio aberto listado pelo script 2/2; fechado, calado 1/1; em
      `--to review`, calado 1/1. Selftest do script: 41 decisões. Conta sem tipos avisada na prévia 2/2.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - A primeira prévia na conta pessoal não abriu o template: o corpo começou por Context, sem Summary. Ela também leu os tipos do dono do
        quadro, e não do dono do repositório. O passo 7 passou a mandar ler o template inteiro em toda execução e a consultar o dono certo,
        e o passo 8 recusa um corpo sem Summary. Repetida a sessão, os dois saíram certos.
      - A criação em conta sem tipos não foi exercitada, só a prévia.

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
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
