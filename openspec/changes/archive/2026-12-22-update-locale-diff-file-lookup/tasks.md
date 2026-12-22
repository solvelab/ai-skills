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

      Lidos em 2026-12-22, em `69fa4f3`: `skills/code-locale/references/check-identifier-locale.py`,
      `skills/code-locale/references/check-prose-locale.py`, `skills/code-locale/SKILL.md`,
      `claude/global/hooks/locale-stop-gate.py`, `claude/global/hooks/locale-rite.py`, `.github/workflows/ci.yml` e
      `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      O caso da issue com um identificador no fim do mesmo arquivo, no detector de `69fa4f3`:
      ```
      git diff | check-identifier-locale.py --diff - --no-english           -> findings: 1 (usuario_count, linha 8)
      cd pkg && git diff | check-identifier-locale.py --diff - --no-english -> findings: 2 (instalação, usuario_count)
      ```
      A linha `index` traz o identificador do arquivo na árvore de trabalho: `git diff n.py` -> `index ea18fc8..2d2bd77 100644`.
      Versões: `openspec --version` -> `1.6.0`; `python3 --version` -> `Python 3.14.5`.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não medido: um repositório com o formato SHA-256, e um filtro `clean`/`smudge` próprio. Medidos `core.autocrlf`, em
      que o identificador bate com o texto em LF, e `ident`, em que não bate e o resultado é o de antes.

- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Não relacionado, não feito: a linha `\ No newline at end of file` conta como linha do arquivo em `scan_diff`. As
      linhas adicionadas depois dela saem com o número errado, e a prosa dentro de uma docstring é acusada, da raiz também.


## 2. Detector de identificadores

- [x] 2.1 `--selftest`: casos de dois arquivos com o mesmo caminho relativo, vistos falhar na versão atual
- [x] 2.2 `new_version`: raiz primeiro, próxima pasta quando o arquivo não confere, identificador da linha `index`
      quando dois arquivos conferem
- [x] 2.3 KNOWN LIMIT 7, `metadata.version` de `code-locale` e cópias do `generate.sh`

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

      O exemplo da issue, sem alteração, num repositório descartável, com o detector de antes e o desta change:
      ```
      git diff | python3 "$CHECK" --diff - --no-english           -> antes: findings: 0 ; agora: findings: 0
      cd pkg && git diff | python3 "$CHECK" --diff - --no-english -> antes: findings: 1 ; agora: findings: 0
      ```
      O `pre-commit-locale.sh` instalado, com commits feitos de `pkg/`: a frase em português entrou, e `usuario_count` foi
      recusado na linha 8. O `locale-stop-gate.py`, com um evento `Stop` e `cwd` em `pkg/`: vazio para a frase, `block` com
      `x.py:9` para o identificador.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Prosa plantada numa docstring de 6 arquivos deste repositório que têm par em `plugins/`, lida da subpasta: falsos
        achados antes 6/6, agora 0/6.
      - Identificador plantado nos mesmos arquivos: 6/6 acusados antes e agora. Resultado igual ao da raiz: antes 0/6, agora 6/6.
      - 200 commits reais, da raiz e de três subpastas: 0 de 200 com resultado diferente entre as versões.
      - Casos novos do selftest: 21/21. Com a busca publicada no lugar da nova, 6 de 21 falham, todos numa subpasta.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      A primeira versão desta change exigia as linhas de contexto e deixava passar um identificador no pre-commit quando a
      linha vizinha mudava depois do `git add`. A revisão achou, e a regra saiu (design.md, D4).
      A segunda revisão achou uma linha cortada numa quebra de página e começada por `index` que deixava de ser contada:
      corrigido, com caso no selftest.
      Continua como antes: se o arquivo da raiz foi editado depois do `git add` e o da subpasta tem as mesmas linhas nos
      mesmos números, a subpasta lê o arquivo dela (KNOWN LIMIT 7).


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

      `README.md` não descreve a busca do arquivo; composição do catálogo inalterada.

- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)

      Depois do merge do #434 (`71aff5a`, release v3.28.8): `openspec archive update-locale-diff-file-lookup --yes`.
