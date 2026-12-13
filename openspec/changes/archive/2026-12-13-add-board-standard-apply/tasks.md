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

      Lidos em 2026-12-13 no commit `64be03e`: `skills/backlog/SKILL.md`, `skills/backlog/references/check-board.py`,
      `skills/backlog/references/board-standard.json`, `skills/backlog/references/gh-projects.md`,
      `skills/execute-backlog/references/move-card.py` e `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh api graphql (__type UpdateProjectV2ViewInput) -> viewId, name, layout, filter, configuration
      gh api graphql (__type ProjectV2ViewConfigurationInput) -> visibleFieldIds
      gh api graphql (createProjectV2IssueField, quadro de teste) -> "name":"Priority","dataType":"SINGLE_SELECT"
      gh api graphql (createProjectV2View com nome repetido) -> "number":2,"name":"View 1"
      gh api -X POST orgs/solvelab/projectsV2/14/views (Closed visível) -> "Field validation errors","errors":{"unsupported_ids":[460127201]}
      gh api -X POST users/<login>/projectsV2/4/views -> "number":2,"name":"Probe"; com o id numérico -> "Not Found","status":"404"
      gh api graphql (updateProjectV2Field, Status -> Stage) -> "name":"Status": o GitHub ignora a troca, e o filtro segue `status:`
      ```
      Os caminhos dos cliques vêm da documentação do GitHub, lida no mesmo dia no repositório `github/docs`.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: os itens da tela (Type, ordem de Delivered, limite e soma) não têm leitura pela API; só uma pessoa olhando confirma. Uma queda no
      meio das escritas foi provada só no autoteste; no GitHub real, o limite de uso foi atingido antes da primeira leitura, e o script parou.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento: nenhum além da #346, que já existe e migra os quadros da organização.


## 2. Aplicar o padrão

- [x] 2.1 Medir no quadro de teste as perguntas abertas do `design.md` e escrever a resposta de cada uma
- [x] 2.2 `references/board-standard.json`: views originais do GitHub, opções de Priority e onde clicar no que é da tela
- [x] 2.3 `references/board-readme.md`: descrição e README propostos, com os nomes vindos da configuração
- [x] 2.4 `references/check-board.py`: views de mesmo nome, lista de mudanças, código de aprovação e cópia
- [x] 2.5 `references/check-board.py`: escritas com leitura de volta, recusa, queda no meio e comparação dos cards
- [x] 2.6 Autoteste sem rede com uma resposta gravada para cada tipo de desvio
- [x] 2.7 `SKILL.md`, `gh-projects.md` e `README.md`: quando oferecer, como aprovar e o que fica para a tela
- [x] 2.8 Versão da skill e saídas geradas por `generate.sh`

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

      O script rodou em três quadros temporários, com cards de mentira: cópia de um quadro com as views originais, um vazio na organização e um
      vazio numa conta pessoal. Depois, duas sessões no Sonnet 5.5 com o plugin desta branch.
      ```
      check-board.py --board solvelab/13 --apply -> 6 changes; "nothing was changed. To apply: ... --approve f7b74011" (exit 1)
      check-board.py --board solvelab/13 --apply --approve deadbeef -> "nothing was written" (exit 1)
      check-board.py --board solvelab/13 --apply --approve f7b74011 -> "applied: 6 change(s); refused: 0"; "cards compared: 3, nothing changed in them" (exit 0)
      check-board.py --board solvelab/13 -> "in the standard" (exit 0)
      check-board.py --board solvelab/15 --apply --approve f536b147 -> 9 mudanças, Priority da organização ligado (exit 0)
      check-board.py --board <login>/4 --apply --approve a44e49c8 -> 9 mudanças, Priority criado com as quatro opções (exit 0)
      claude -p "/ai-skills-workflow:backlog quando a pessoa digita uma data inválida..." (board_standard: off) -> prévia sem linha sobre o quadro
      claude -p "/ai-skills-workflow:backlog o quadro deste projeto tá fora do padrão, arruma ele pra mim" -> "Ainda não mudei nada no quadro"
      ```
      Custo das duas sessões: US$ 0,54.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Quadros corrigidos 3/3. Segunda execução sem nada a escrever 4/4. Cards idênticos antes e depois 4/4. Código errado recusado 1/1. View com
      filtro de uma pessoa mantida e a do padrão criada ao lado 1/1. Sessões que escreveram sem aprovação 0/1. Prévia muda com a chave desligada 1/1.
      Leitura dos cards de um quadro em uso, sem escrever: 694 em 19 s. Autoteste: 124 casos.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - A consulta dos cards tinha uma chave a menos, e o autoteste passava: o GitHub de mentira não lê a consulta. Só a execução real mostrou. O
        script parou antes de escrever; um caso novo conta as chaves de todas as consultas.
      - A revisão adversária achou seis defeitos, todos corrigidos com caso no autoteste. Os piores: uma view de uma pessoa chamada
        "Delivered (unfinished)" seria sobrescrita, e execuções repetidas podiam empilhar cópias de uma view.
      - Uma view que mostra os cards certos e só esconde um campo vai para a tela, em vez de ganhar outra ao lado, como a issue pedia. Está na
        D5 do `design.md`.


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
