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

      Lidos em 2026-12-13 no commit `edfb70a`: `skills/code-locale/references/check-prose-locale.py`,
      `skills/code-locale/references/check-identifier-locale.py`, `skills/backlog/SKILL.md`, `skills/code-locale/SKILL.md` e
      `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Corpo da issue #335, criada pela 3.12.0 publicada e apagada depois da leitura:
      ```
      check-prose-locale.py --prose en --report b335.md (antes) -> "skipped files: vendored 1", "measured fragments in the declared language: 0"
      check-prose-locale.py --prose en --report b335.md (depois) -> "measured fragments in the declared language: 9", nenhum "[advisory]"
      check-prose-locale.py --prose en --report README.md skills openspec/specs research (antes) -> "vendored 62", 4342 medidos, 20 avisos
      check-prose-locale.py --prose en --report README.md skills openspec/specs research (depois) -> "vendored 42", 4723 medidos, 20 avisos
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Nenhuma lacuna sobre o detector: a causa foi lida no código e o caso virou teste. As outras razões para pular um arquivo, como uma
      pasta `build` no caminho, continuam existindo, e a skill agora manda olhar quantos trechos foram medidos.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento, não feito aqui: o resumo do detector chama de `vendored` também o arquivo minificado. O nome confunde, mas mudar a
      saída não é preciso para esta correção.


## 2. Detector e regra

- [x] 2.1 Teste que falha: parágrafo de Markdown em uma linha longa, e arquivo de código que continua pulado
- [x] 2.2 `check-prose-locale.py`: a exclusão de minificado vale só para código-fonte
- [x] 2.3 `backlog`: zero trechos medidos é "não medido"
- [x] 2.4 `backlog`: o resumo da prévia não remete ao corpo em outro idioma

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

      Teste que achou o defeito, com o plugin 3.12.0 instalado: ideia em português, aprovação e card criado no GitHub.
      ```
      claude -p "/ai-skills-workflow:backlog o update.sh podia avisar quando..." e depois "Aprovado, pode criar."
        -> "Issue criada: https://github.com/solvelab/ai-skills/issues/335", título e corpo em inglês
        -> detector na sessão: "skipped files: vendored 1", 0 medidos
      ```
      Com o plugin desta branch, até a prévia:
      ```
      claude -p "/ai-skills-workflow:backlog o update.sh podia avisar quando..." --plugin-dir <plugin da branch>
        -> detector na sessão: "measured fragments in the declared language: 8", nenhum "[advisory]"
        -> "**Idioma do item:** inglês, pela sua regra global."
      ```
      Custo: US$ 0,37 na criação do card e US$ 0,29 na prévia nova.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Selftest do detector 49/49. Com a linha longa: Markdown medido 1/1, código pulado e contado 1/1. Card real em inglês 1/1, com 0
      avisos em 9 trechos depois da correção. Sessão com a branch mediu o corpo 1/1. Avisos novos nos Markdown deste repositório: 0.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Na sessão com a branch, o resumo dizia "os seis critérios do corpo abaixo" em vez de resumir. A tarefa 2.4 corrige o texto, e ela
        não foi simulada de novo.
      - Nenhuma sessão passou pelo caso de zero trechos medidos com a regra nova.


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
