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

      Lidos em 2026-12-12 no commit `0c0875f`: `generate.sh`, `README.md`, `skills/sprite-animation/SKILL.md`,
      `skills/react-api-client/SKILL.md`, `skills/fivem-nui-react/SKILL.md`, `openspec/specs/skills-authoring/spec.md` e
      `openspec/specs/skills-catalog/spec.md`. As três fontes foram baixadas nos commits da issue.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      O painel do decision-hub antes (`4f9a07b`) e depois (`d2d49ed`), com API simulada, medido pelo trecho extraído do
      próprio `floor.md`:
      ```
      node snip2.mjs floor.md (antes, 390 px, /versions)  -> "low":[["ATIVA",3.65]]
      node snip2.mjs floor.md (depois, 390 px, /versions) -> "low":[["Usar",4.17],["Ensinar",4.17],["Conectar programas",4.17]]
      node snip2.mjs floor.md (página em branco)          -> "texts":0,"overflow":0,"low":[]
      node w.mjs (bloco de 600 px, emulação de celular)   -> innerWidth 608, clientWidth 390
      chrome --headless=new --window-size=390,844         -> 500
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      - O disparo da descrição numa sessão nova não foi exercitado: o login do `claude` no terminal expirou.
      - O exercício usou o mesmo painel que a skill traz como exemplo, então parte dos achados já estava nela.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      O painel aprovado do decision-hub tem bordas de campo em 1,3:1 e dicas em 2,63:1; fica para uma issue de lá.

## 2. Skill

- [x] 2.1 `skills/ui-design/SKILL.md`
- [x] 2.2 `references/`: piso, texto, padrões recusados e fontes
- [x] 2.3 Registro no plugin, no `generate.sh` e no `README.md`; referência nas duas vizinhas
- [x] 2.4 Comparação do texto com as fontes
- [x] 2.5 Auditoria pelo `skill-auditor` e exercício numa sessão nova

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

      Um agente de contexto novo carregou a skill e revisou o painel antigo a partir da frase de um dono leigo:
      ```
      revisão pedida em português -> 20 achados, capturas de 26 situações em 1280 e 390 px
      defeitos que o dono apontou -> rótulos do contrato (itens 1, 6, 7), tela sem explicação (item 2), sem hierarquia (item 18)
      fora do exemplo da skill    -> versão reprovada com "Promover" em destaque (item 4)
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Defeitos apontados pelo dono: 3/3 encontrados.
      - Trecho de medição: 30/30 telas medidas, 15 por largura.
      - Auditoria: 14/14 achados resolvidos no texto.
      - Comparação com as 7 fontes: nenhuma sequência de 7 palavras em comum.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      O exercício e a auditoria acharam falhas na primeira versão, todas corrigidas: o critério de medição aprovava uma página em
      branco, a largura saía errada em emulação de celular, e bordas de campo e dicas não eram medidas.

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

      `npx -y skills add <worktree> --list` -> `Found 41 skills`.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      `README.md` e as descrições dos plugins contam 41 skills; `validate-repo-hygiene.py` -> 0 findings.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #306 (`81290bd`): `openspec archive add-ui-design-skill --yes` ->
      `skills-authoring: update` / `Totals: + 1, ~ 1, - 0, → 0` / arquivada como `2026-12-12-add-ui-design-skill`.
