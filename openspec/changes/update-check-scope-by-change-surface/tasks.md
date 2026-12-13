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

      Lidos em 2026-12-13 no commit `b4ebb4f`: `skills/execute-backlog/SKILL.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/execute-backlog/references/validation-matrix.md`,
      `skills/bug-hunter/SKILL.md`, `agents/bug-hunter-analyst.md`, `skills/openspec-drivezone/SKILL.md`,
      `skills/agent-delegation/SKILL.md`, `.github/workflows/ci.yml` e `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh --version -> "gh version 2.106.0 (2026-11-25)"
      gh pr checks --help -> "Additional exit codes: 8: Checks pending"
      openspec --version -> "1.6.0"
      claude --version -> "2.1.346 (Claude Code)"
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: os tempos por tamanho de pull request vêm da issue #352 e não foram medidos de novo. O ganho de tempo com os níveis
      também não foi medido.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento, não feito aqui: medir o tempo de algumas execuções reais com os níveis, e comparar com a tabela da issue.


## 2. Níveis nas skills

- [x] 2.1 `execute-backlog/references/validation-matrix.md`: níveis, lista do `full`, escolha dos testes, execução completa
- [x] 2.2 `execute-backlog/references/execution-flow.md`: linha do plano, última fatia, nova conferência depois de correção
- [x] 2.3 `execute-backlog/SKILL.md`: passos 7, 10, 11, 13 e 14
- [x] 2.4 `bug-hunter/SKILL.md`: itens da lista por nível
- [x] 2.5 `agents/bug-hunter-analyst.md`: recebe nível e linhas de ataque
- [x] 2.6 `openspec-drivezone/SKILL.md`: grupo obrigatório, profundidade pelo nível
- [x] 2.7 README, versões das skills e cópias geradas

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

      Plugins `workflow` e `testing` desta branch, num repositório descartável com quatro módulos, quatro testes e um pipeline de pull
      request. O `gh` foi um substituto local que só lê duas issues e recusa escrita.
      ```
      claude -p "/ai-skills-workflow:execute-backlog 7" --model sonnet --plugin-dir plugins/workflow --plugin-dir plugins/testing
        -> "**Check level: `local`.** `slugify` has one direct caller", "Left out here: `test_api` and `test_pricing`"
      claude -p "Approved as written. Implement it and stop before step 13" --resume <id>
        -> rodou "python3 -m unittest tests.test_slug tests.test_labels", nenhum agente
      claude -p "/ai-skills-workflow:execute-backlog 8" (mesmas opções)
        -> "**Check level: `full`**, because this changes a public contract that carries money."
      claude -p "Dispatch the agent ai-skills-testing:bug-hunter-analyst ... Check level: area. Lines of attack: Boundaries, Absence."
        -> "RAISE THE LEVEL: this renames a response field in the public HTTP API", "NOT EXAMINED" com as cinco linhas restantes
      ```
      Sete sessões no Sonnet, US$ 1,19 no total.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Com o texto final: isolada planejada como `local` 2/2; contrato público como `full` 1/1; sem agente em `local` 2/2; só os testes do
      nível, e a execução completa feita ou declarada como não feita, 2/2; plano parado à espera de aprovação 4/4; agente limitado às
      linhas pedidas 1/1 e avisando o nível baixo 1/1.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Na primeira rodada a mudança isolada saiu `area`. A fronteira entre `local` e `area` estava vaga, e a tabela passou a dizer que conta
        o alcance: quem usa foi achado e lido, e o efeito acaba ali. Nas duas rodadas seguintes saiu `local`.
      - O relatório da segunda rodada não dizia quais itens da lista adversarial foram aplicados. Depois do ajuste, a sessão nomeou os
        casos (vazio, só pontuação, não ASCII), mas não os títulos dos itens da lista.
      - Não simulado: a execução inteira de um item `area` ou `full`, o push e a leitura do pipeline.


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
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
