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

      Lidos em 2026-12-13 no commit `745259e`: `skills/backlog/SKILL.md`, `skills/backlog/references/split-decision.md`,
      `skills/backlog/references/issue-template.md`, `skills/execute-backlog/references/split-sets.md`,
      `skills/execute-backlog/references/validation-matrix.md`, `skills/bug-hunter/SKILL.md`, `.github/workflows/ci.yml` e
      `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      A mudança não traz comando, opção nem nome de API novo. A contradição foi lida nos dois textos:
      ```
      grep -n "two use only" skills/backlog/SKILL.md -> 215: "two use only the blocker link, when one waits for the other"
      grep -n "even of two" skills/execute-backlog/references/split-sets.md -> 166: "so it is the parent even of two parts"
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: a criação das partes com uma issue existente como pai não foi executada, porque a simulação para na prévia. A opção
      `--parent` do `gh issue create` já tinha sido provada no #327.
- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Nenhum acompanhamento novo. A #361, que cita esta issue como exemplo, já existia e não foi tocada.

## 2. Pai de uma issue dividida

- [x] 2.1 `backlog/SKILL.md`: passo 8, a issue existente é o pai, mesmo de duas partes; passo 10, ela não é criada nem editada
- [x] 2.2 Versão da skill e cópias geradas por `generate.sh`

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

      Skill deste branch em duas sessões no Sonnet, num repositório temporário com um `gh` falso que recusa escrita:
      ```
      claude -p "/ai-skills-workflow:backlog Divida a issue #7 em duas partes: ..." --plugin-dir plugins/workflow
        -> "A #7 vira a issue pai e o texto dela não muda", cartão com "| Pai | #7 | #7 |", nenhuma escrita
      claude -p "/ai-skills-workflow:backlog Quero que a recepção cancele ... São dois itens." --plugin-dir plugins/workflow
        -> "Não há item pai nem bloqueio entre eles", cartão com "| Parent / bloqueios | vazio | vazio |", nenhuma escrita
      ```
      Custo das duas: US$ 0,47.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Issue existente em duas partes: mostrou o pai nas duas 2/2. Ideia nova em dois itens: ficou sem pai 2/2. Escritas no GitHub
      tentadas: 0 nas duas sessões.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Nada escapou. A versão anterior não foi rodada com o mesmo pedido: o defeito está provado pela leitura dos dois textos, não por
        uma execução que falhou.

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
