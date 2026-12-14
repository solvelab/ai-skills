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

      Lidos em 2026-12-14 no commit `7695d6c`: `skills/backlog/SKILL.md`, `skills/backlog/references/board-standard.json`,
      `skills/backlog/references/check-board.py`, `skills/backlog/references/gh-projects.md`,
      `skills/execute-backlog/references/validation-matrix.md`, `.github/workflows/ci.yml` e `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh api graphql (solvelab projectV2 3, views.sortByFields/groupByFields) -> "Delivered sort=["Closed DESC"] group=[]"; Backlog sort=["Priority ASC"]
      gh project copy --help -> "--source-owner", "--target-owner", "--title", "--drafts"; gh project mark-template --help -> "--owner", "--undo"
      gh --version -> gh version 2.106.0 (2026-11-25)
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: nenhuma que a mudança afirme sem prova. Os parâmetros do endereço (`sortedBy[direction]`, `sortedBy[columnId]`,
      `groupedBy[columnId]`, `visibleFields`) vêm da sessão da #346 e foram executados em 2026-12-14 no quadro temporário 19: com Closed ASC e
      Status salvos, a conferência acusou `view Delivered differs in sort, grouping`. O atraso medido foi de 4 s, 4 s e 4 s em 3 gravações. O
      botão hoje é **Save view**, com um segundo **Save** no diálogo; que a falta desse segundo clique causou as duas views da #346 não está provado.
- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Nenhum acompanhamento novo.

## 2. Ordem de Delivered e modelo de quadro

- [x] 2.1 `board-standard.json`: ordem de Delivered (`by_hand`), sem agrupamento, e sem o item correspondente em `eye`
- [x] 2.2 `check-board.py`: `--apply` não aplica a ordem `by_hand` e avisa na lista; autoteste com a ordem certa, outra ordem e agrupado
- [x] 2.3 `gh-projects.md`: tabela de limites, passos do modelo, opções da view pelo endereço e como conferir
- [x] 2.4 Versão da skill e cópias geradas por `generate.sh`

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

      O script rodou nos dez quadros abertos da organização (só leitura) e num quadro temporário criado do modelo seguindo só os passos escritos
      em `gh-projects.md`. Nenhuma sessão de modelo foi executada: a mudança é um script e dois textos de referência.
      ```
      python3 skills/backlog/references/check-board.py --board solvelab/N (N = 1..7, 9, 11, 12) -> "in the standard" nos dez
      gh project copy 3 --source-owner solvelab --target-owner solvelab --title "TEMP-353-delete-me" -> 19, https://github.com/orgs/solvelab/projects/19
      python3 skills/backlog/references/check-board.py --board solvelab/19 -> "out of the standard: 0 broken, 2 different" (sem descrição, sem README)
      python3 skills/backlog/references/check-board.py --board solvelab/19 --apply --approve 39888244 -> "done: the description is written", "done: the README is written", "in the standard"
      python3 skills/backlog/references/check-board.py --selftest -> selftest OK: 130 decisions
      ```
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Delivered com outra ordem, sem ordem e agrupado acusados 3/3 no autoteste, e 1/1 em quadro real (19). Ordem certa e quadros reais aprovados 11/11 (ordem certa no
      autoteste e dez quadros reais, mais a cópia do modelo). `--apply` sobre desvio só de ordem ou agrupamento escreveu 0 vezes, 2/2. View
      Delivered criada sem `sort_by` por Closed, 1/1. Mutação da regra `by_hand` derrubou 2 casos do autoteste, e a segunda mutação (sem o
      filtro em `desired()`) derrubou 2. Escapa, por desenho: Type, limite e soma continuam só na tela.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - O primeiro conjunto de testes não pegava a criação de Delivered com a ordem por Closed (o FakeGitHub só recusa Closed nos campos visíveis,
        e o caso das views padrão ajusta em vez de criar). Entrou um caso com Delivered ausente, que a mutação derruba.
      - Provado depois, em quadro real (19, 2026-12-14): ordem Closed ASC e agrupamento por Status acusados como "0 broken, 1 different";
        `--apply` respondeu "nothing the API can correct" com o endereço da view; o endereço com `visibleFields` com e sem Type foi gravado e
        conferido em `#memex-views`. O texto dizia "Save changes": o botão é **Save view** e pede um segundo **Save**; corrigido.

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
