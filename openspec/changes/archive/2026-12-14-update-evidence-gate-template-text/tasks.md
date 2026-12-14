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

      Lidos em 2026-12-14 no commit `89793cd`: `scripts/validate-rite-evidence.py`, `openspec/schemas/skills-rite/templates/tasks.md`, `openspec/specs/skills-catalog/spec.md` (os dois requisitos), `scripts/validate-rite.sh` e a change arquivada `openspec/changes/archive/2026-12-14-add-session-name-from-issue/tasks.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      openspec --version -> 1.6.0
      python3 scripts/validate-rite-evidence.py (copia do modelo com todas as caixas marcadas, antes da correcao) -> falhas em E.1, E.2, S.1, S.2; E.3, E.4, S.3 passam
      git log --format=%h -- openspec/schemas/skills-rite/templates/tasks.md -> 6 versoes; so a frase de E.4 mudou (f0f6c84, #361)
      difflib.SequenceMatcher(frase antiga de E.4, frase atual) -> 0.69; respostas arquivadas baseadas na antiga -> 0.61 a 0.69
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: não há como separar redação antiga sozinha de redação antiga com resposta curta por similaridade; entra como limite conhecido 8, impresso no relatório e medido no selftest. Não foi lido o histórico do git em tempo de execução (clone raso no CI).

- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Acompanhamento sem relação: nenhum. O modelo `templates/tasks.md` não muda; o script o lê.

## 2. Regra no gate

- [x] 2.1 `scripts/validate-rite-evidence.py`: ler a frase de E.3, E.4 e S.3 do modelo (`parse_boxes` sobre `templates/tasks.md` do `root`); resíduo sem palavra é recusado; modelo ilegível ou sem a caixa vira achado `template text`
- [x] 2.2 Cabeçalho do script: o limite conhecido 8 (redação antiga), o limite do resíduo de uma palavra ("frase + Checked" passa) e a descrição da regra nova
- [x] 2.5 Linha de relatório (sem achado, sem mudar a saída) para caixa marcada que não traz a frase atual, junto ao relatório de densidade
- [x] 2.3 `--selftest`: três defeitos com o texto do modelo real, modelo reescrito, modelo ilegível, modelo sem a caixa, controles que passam, escape da redação antiga
- [x] 2.4 Medição nos arquivados: contagens antes e depois, no corpo do PR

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
      python3 scripts/validate-rite-evidence.py --selftest -> 13/13 defect classes detected, 3/3 genuine boxes silent, 3/3 known escapes stayed silent
      python3 scripts/validate-rite-evidence.py (modelo todo marcado) -> ::error ... E.3 repeats the sentence of the template and adds nothing — write a gap beyond it
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Defeitos 13/13 pegos (3 com a frase real do modelo, 1 com o modelo reescrito, 2 de modelo ilegível ou sem caixa); controles 3/3 em silêncio; escapes conhecidos 3/3 sem achado, com a linha de relatório impressa em 2/2 onde é exigida. Arquivados: 1 de 277 caixas E.3/E.4/S.3 marcadas recusada (S.3 de `2026-09-06-add-information-architecture-rules`); 164 de 277 não trazem a frase atual (60 delas E.4 com a frase antiga) e viram linha de relatório. Sem a correção o selftest sai 1 (9/13).

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nada escapou ao esperado. Ruído a olhar: a linha de relatório apareceria em 164 de 277 caixas se os arquivados fossem ativos, porque a maioria troca a frase por texto próprio; só relatório, sem mudar a saída.

## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

      Não se aplica: nenhuma skill é tocada nesta change.

- [x] Q.2 All touched skill content in English (catalog locale)

      Não se aplica: nenhuma skill é tocada nesta change.

- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

      Não se aplica: nenhuma skill é tocada nesta change.

- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

      Não se aplica: nenhuma skill é tocada nesta change.

- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

      Não se aplica: nenhuma skill é tocada nesta change.

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate update-evidence-gate-template-text --strict` -> valid.

- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      Nenhuma skill entra, sai ou muda; catálogo intacto.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Nenhuma documentação de composição ou uso muda; o cabeçalho do script traz os limites 8 a 10.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
