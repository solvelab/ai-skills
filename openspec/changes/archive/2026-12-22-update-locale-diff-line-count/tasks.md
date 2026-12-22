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

      Lidos em 2026-12-22, em `1ca8bab`: `skills/code-locale/references/check-identifier-locale.py`,
      `skills/code-locale/references/check-prose-locale.py`, `skills/code-locale/SKILL.md`,
      `claude/global/hooks/locale-stop-gate.py`, `.github/workflows/ci.yml` e `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      O exemplo da issue, com os detectores de `1ca8bab`:
      ```
      git diff | python3 "$CHECK" --diff - --no-english       -> a.py:5: instalação ; findings: 1
      git diff | python3 "$PROSE" --prose en --diff -         -> b.py:4: [gating] comment reads as pt (a linha certa é a 3)
      ```
      O texto da nota: `git show v2.47.3:xdiff/xutils.c`, do repositório do git -> `(char *) "\n\\ No newline at end of file\n"`,
      sem tradução.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: a nota traduzida do `diff -u` do GNU (só há inglês instalado aqui) e o Python no Windows.

- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Não relacionado, não feito: no texto do Stop gate, uma linha apagada que é cortada numa quebra de página deixa um resto
      sem sinal, e esse resto conta como linha do arquivo. O achado seguinte sai na linha 5 no lugar da 4.
      Também não relacionado: uma linha adicionada que começa com `++`, como `++usuario;`, não é lida no `--diff`; e uma quebra
      de página acima do trecho alterado faz o detector recusar o arquivo e ler só as linhas adicionadas.

## 2. Contagem das linhas no `--diff`

- [x] 2.1 `--selftest` dos dois detectores: casos com a nota, vistos falhar na versão atual
- [x] 2.2 `scan_diff` dos dois detectores: a nota não conta, com `NO_NEWLINE_NOTE` definida uma vez
- [x] 2.3 `metadata.version` de `code-locale` e cópias do `generate.sh`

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

      Num repositório descartável, com os detectores e os hooks de antes e os desta change:
      ```
      git diff | python3 check-identifier-locale.py --diff - --no-english -> antes: a.py:5: instalação ; agora: a.py:6: usuario_count
      locale-stop-gate.py com um evento Stop, só prosa adicionada         -> antes: block a.py:5 ; agora: vazio
      pre-commit-locale.sh instalado, commit só com prosa                 -> antes: refused ; agora: o commit entra
      pre-commit-locale.sh instalado, commit do exemplo da issue          -> agora: a.py:6: usuario_count, refused
      git diff | python3 check-prose-locale.py --prose en --diff -        -> antes: b.py:4 ; agora: b.py:3
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Pelo caminho do usuário, 8 situações (CLI, Stop gate e pre-commit; só prosa, exemplo da issue e detector de prosa):
        certas antes 0/8, agora 8/8.
      - 300 commits reais, 11 com a nota: 0 com resultado diferente entre as versões. Eles não exercitam o defeito.
      - Os 11 diffs com a nota e sem ela, em LF e em CRLF: 0 de 22 com resultado diferente.
      - Casos novos do selftest: 15/15. Na versão publicada, 7 dos 15 falham; os outros protegem o que já estava certo.
      - 4.000 diffs gerados pela revisão, antes da correção do CRLF: 0 com resultado errado; na versão publicada, de 69 a 118
        em cada 500.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      A revisão adversarial achou três coisas nesta change. Um patch salvo com CRLF e lido com `--diff -` ainda contava a nota:
      corrigido, com caso no selftest. O selftest deixava passar condições erradas: agora as seis condições erradas testadas
      reprovam nos dois detectores. O resto de uma linha cortada que é exatamente o texto da nota deixa de ser contado, o que
      antes saía certo: ficou como limite declarado (design.md, riscos, e KNOWN LIMIT 7).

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

      `npx -y skills add <worktree> --list` -> `Found 41 skills`, o número de pastas em `skills/`.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Composição do catálogo e modo de uso não mudam. O limite novo está no KNOWN LIMIT 7 do detector.

- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
