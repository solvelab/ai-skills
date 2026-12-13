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

      Lidos em 2026-12-13 no commit `10cbc38`: `claude/global/personal-rules.md`, `skills/backlog/SKILL.md`,
      `skills/backlog/references/issue-template.md`, `skills/execute-backlog/SKILL.md`, `skills/code-locale/SKILL.md`,
      `skills/code-locale/references/glossary-protocol.md`, `skills/code-locale/references/check-prose-locale.py`,
      `openspec/specs/skills-catalog/spec.md` e `openspec/specs/skills-authoring/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Corpos reais das issues, baixados com `gh issue view <n> --json title,body`:
      ```
      check-prose-locale.py --prose en --report b329.md -> "findings: 0", 11 linhas "[advisory]", exit 0
      check-prose-locale.py --prose en --report b325.md -> 13 linhas "[advisory]", exit 0
      check-prose-locale.py --prose en --report b322.md -> 13 linhas "[advisory]", exit 0
      check-prose-locale.py --prose en --report b332.md -> 0 linhas "[advisory]", exit 0 (igual em 327, 328, 294, 107 e 60)
      check-prose-locale.py --prose fr --report b329.md -> "error: --prose 'fr': accepted values are pt-BR, pt, en, en-US", exit 2
      openspec --version -> 1.6.0
      ```
      Num Markdown montado com título, cabeçalho e tabela em português, o detector só avisou os parágrafos, o item de lista e o bloco
      recolhido.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      - O caminho completo, com o item criado no GitHub, não foi testado. Está em aberto no `design.md` e depende da próxima ideia real.
      - O detector não mede título, tabela nem cabeçalho curto. A regra manda quem escreve reler essas partes.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamentos, não feitos aqui:
      - Card completo na criação, com tipo, dependências e item pai: é a #327.
      - O idioma de commits e PRs segue como estava.


## 2. Regras e skills

- [x] 2.1 `claude/global/personal-rules.md`: texto de issue em inglês em todo repositório
- [x] 2.2 `backlog`: fontes do idioma, resumo na prévia e conferência antes de criar
- [x] 2.3 `backlog/references/issue-template.md`: aponta para a seção nova, e os cabeçalhos, os da tabela do glossário incluídos, seguem o corpo
- [x] 2.4 `execute-backlog`: o comentário segue o idioma do item
- [x] 2.5 `code-locale` e `glossary-protocol.md`: a exceção para texto de issue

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

      Duas sessões reais com o plugin desta branch, no Sonnet 5.5, até a prévia. Um `gh` de teste recusava escritas.
      ```
      claude -p "/ai-skills-workflow:backlog o update.sh podia avisar quando a versão do plugin..." --plugin-dir plugins/workflow
        -> "**Título:** `Warn in update.sh when installed plugins are behind the repository version`"
        -> "**Idioma:** inglês, pela tua regra global (issues sempre em inglês). Detector: 0 avisos."
      claude -p "/ai-skills-workflow:backlog a recepção precisa ver a lista dos horários..." --setting-sources project
        -> "**Idioma:** português, o mesmo do `README.md`"
      ```
      Custo: US$ 0,33 e US$ 0,17.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Item em inglês a partir de ideia em português 1/1. Item em português onde o README é em português e nenhuma regra do usuário foi
      carregada 1/1. Prévia com idioma e fonte 2/2. Detector rodado pela sessão 2/2, com 0 avisos em 2/2 corpos. Resumo em português com
      título, objetivo, escopo, fora, aceite, campos e spec 1/1. Tentativas de escrita no GitHub 0.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Nenhuma sessão precisou corrigir um trecho: os dois corpos saíram sem avisos. A correção depois de um aviso não foi exercitada.
      - Na segunda sessão, o chat e o README estavam no mesmo idioma. Ela prova que o item fica em português, e não que o README vence
        um chat em outro idioma.
      - A criação no GitHub não foi exercitada, de propósito.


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
