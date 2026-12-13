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

      Lidos em 2026-12-13 no commit `7e56fa9`: `skills/backlog/SKILL.md`, `skills/backlog/references/backlog-config.md`,
      `skills/execute-backlog/references/move-card.py`, `.github/workflows/ci.yml`, `generate.sh` e
      `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh api graphql (projectV2 3: fields, views, workflows) -> Priority SINGLE_SELECT []; 4 views; 6 de 6 automações ligadas
      gh api graphql (projectV2 7) -> "V 1 View 1 TABLE_LAYOUT filter=null"; 1 de 6 automações ligadas; sem Priority
      gh api graphql (projectV2 12) -> Backlog, Priority board, Team items, Roadmap, My items; "filter=null"
      gh api graphql (repositoryOwner ... on ProjectV2Owner, número 999) -> "Could not resolve to a ProjectV2 with the number 999.", exit 1
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: a consulta por `repositoryOwner` foi feita só em organização. Um quadro de conta pessoal não foi lido.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento, não feito aqui: a #344 e a #346 falam em nove quadros abertos, e hoje são dez (o Bisclip é novo).

## 2. Padrão, conferência e aviso

- [x] 2.1 `references/board-standard.json`: colunas, campos, views, automações, descrição e README, e a lista "conferir no olho"
- [x] 2.2 `references/check-board.py`: leitura, comparação em dois níveis, relatório e códigos de saída
- [x] 2.3 Autoteste sem rede: no padrão, views originais, sem Priority e com automações desligadas, ilegível, colunas renomeadas, chave desligada
- [x] 2.4 `SKILL.md`: verificação inicial, linha na prévia e fim do assistente de configuração
- [x] 2.5 `backlog-config.md`: chave `board_standard`
- [x] 2.6 Passo no CI, versão da skill, README e saídas geradas por `generate.sh`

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

      O script rodou em quadros reais, só leitura. Depois, uma sessão real no Sonnet 5.5, com o plugin desta branch, num clone do repositório
      de simulação configurado para o quadro 7, parada na prévia.
      ```
      python3 skills/backlog/references/check-board.py -> solvelab/3 "AI-SKILLS": in the standard (exit 0)
      python3 skills/backlog/references/check-board.py --board solvelab/12 -> out of the standard: 0 broken, 6 different (exit 1)
      python3 skills/backlog/references/check-board.py --board solvelab/7 -> out of the standard: 6 broken, 6 different (exit 1)
      python3 skills/backlog/references/check-board.py --board solvelab/999 -> not checked: board solvelab/999 not found or not visible to this token (exit 3)
      claude -p "/ai-skills-workflow:backlog quando a pessoa digita uma data inválida no comando, ele mostra uma lista vazia. ..." --plugin-dir plugins/workflow
        -> "Board `solvelab/7` fora do padrão: 6 quebrados, 6 diferentes. Lista: `python3 .../check-board.py`"
      ```
      Custo da sessão: US$ 0,36.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Quadros reais fora do padrão acusados 2/2. Quadro de referência aprovado 1/1. Não conferido, nunca aprovado, 4/4 (quadro inexistente, sem
      configuração, skill instalada sozinha, chave desligada). Raiz de workspace lida 1/1. Aviso na prévia 1/1. Issues criadas no GitHub: 0.
      Autoteste: 48 casos.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - A primeira versão dava à view que existe e só difere a causa da view que falta ("has no board to read"). Só apareceu no quadro 12; a
        causa agora vem de cada diferença, com caso no autoteste.
      - A causa de "colunas fora de ordem" dizia que as skills moveriam o card na ordem errada. O `move-card.py` usa a ordem da configuração; o
        texto foi corrigido.
      - A prévia com a chave desligada não foi simulada numa sessão: só o script foi rodado com ela.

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
