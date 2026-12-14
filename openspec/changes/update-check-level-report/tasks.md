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

      Lidos em 2026-12-14 no commit `dcf82c2`: `skills/execute-backlog/SKILL.md`, `skills/execute-backlog/references/validation-matrix.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/bug-hunter/SKILL.md`, `research/execution-routing/measure.py`,
      `.github/workflows/ci.yml` e `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh pr view N --json additions,deletions,createdAt (N = 357 362 365 367 368 371) -> "743/48", "561/69", "394/18", "489/29", "898/98", "468/3"
      gh api repos/solvelab/ai-skills/pulls/N/files (soma por pasta) -> openspec/ e plugins/ somam de 66% a 96% das linhas de cada PR
      openspec new change update-check-level-report --schema skills-rite -> "Created change 'update-check-level-report'"
      grep -n "re-runnable backing" openspec/specs/skills-catalog/spec.md -> 1726: ### Requirement: A published cost claim carries re-runnable backing
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: o método de #352 não está escrito de forma precisa na issue, na change arquivada nem no PR 354. A definição usada foi
      reconstruída do script que rodou, preservado na transcrição da sessão que o rodou; isso está dito no registro. Não se sabe quantas
      execuções de outros projetos existem fora do histórico local.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Seguimentos, não feitos aqui: uma linha em `.github/workflows/ci.yml` para o `--selftest` do script novo, e uma frase em
      `execution-flow.md`, *Until the merge*, sobre a lista *Included during the run* depois de uma correção pedida com o PR aberto.

## 2. Títulos dos itens e registro de tempo

- [x] 2.1 `bug-hunter`: *Depth by check level* usa os títulos inteiros e diz o que é um título
- [x] 2.2 `execute-backlog`: linha do plano, matriz de validação e passo 14 dizem "pelo título"
- [x] 2.3 `research/check-levels/`: script com `--selftest`, registro datado e README
- [x] 2.4 Versões das duas skills e cópias geradas por `generate.sh`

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

      ```
      python3 research/check-levels/measure.py --selftest -> "ok    capped: 2 + 10 + 1 min" ... 4 de 4 ok
      python3 research/check-levels/measure.py <transcrição do #368> --end 2026-12-14T01:29:54Z -> "capped 11.6 min, wall 11.6 min, gaps capped 0"
      python3 research/check-levels/measure.py <transcrição do #365> --start 2026-12-14T00:57:33Z --end 2026-12-14T01:03:27Z -> "capped 5.8 min, wall 5.8 min, gaps capped 0"
      ```
      A mudança de texto não roda sozinha: foi lida em `validate-skills.py` (41 skills, 0 achados) e na próxima execução real de `local`.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Script: 4/4 casos do autoteste; 6/6 transcrições reais deram número nas duas pontas (até o PR e até o último commit). Casos hostis que
      tinham de ser ignorados e foram: carimbo inválido, linha que não é objeto, `message` em texto, `input` em texto: 4/4, depois de dois
      defeitos achados e corrigidos. Texto: 10 dos 11 títulos da lista aparecem na tabela e os 10 batem com o negrito de *Universal checklist* (o 11º, *Concurrency at burst, not in pairs*, só entra em `full`, "todos").
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did


      - O script quebrava com carimbo inválido e com `input` em texto (*Boundaries*, *Shape, not just size*); corrigido, com caso no autoteste.
      - Sem `--end`, o script toma o primeiro `gh pr create` do arquivo, e uma sessão com outros PRs (ou um comando que só cita o texto) dá
        número errado: #357 deu 7,1 min e #368 deu 11,0 em vez de 35,3 e 11,6. O registro usa `--end` e o diz.
      - O nome do item em cinco relatórios variava; é isso que o título resolve. Não houve nova execução `local` com o texto novo.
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

      `validate-skills.py`: 41 skills, 0 achados. O `npx skills add --list` não foi rodado aqui (precisa de rede); o `agentskills` roda só no pipeline.
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      README da raiz não muda: nenhuma skill entra ou sai, e `research/` já está descrito.
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
