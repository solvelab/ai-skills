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

      Lidos em 2026-12-13 no commit `809e3d7`: `skills/agent-delegation/SKILL.md`, `skills/execute-backlog/SKILL.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/backlog/references/backlog-config.md`,
      `openspec/specs/skills-catalog/spec.md`, `research/execution-routing/results.md`, `research/execution-routing/README.md`,
      `research/execution-routing/measure.py`, `claude/global/personal-rules.md` e `README.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      python3 research/execution-routing/measure.py --since 2026-12-12 --by-work --markdown -> "operation 791 $76.24 29.3%", "mixed 438 $51.76 19.9%", "validation 294 $40.48 15.6%"
      claude --version -> 2.1.346 (Claude Code)
      gh --version -> gh version 2.106.0 (2026-11-25)
      gh issue comment --help -> "Paths in a `--body-file` are relative to its directory"
      ```
      A ferramenta de agente recebeu `model: haiku` com `effort: low`, e a transcrição do agente registra `claude-haiku-5-5`.

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      - Quanto o lote economiza numa execução inteira não foi medido. Está em aberto no `design.md`.
      - A classificação por tipo de trabalho é aproximada: uma expressão regular lê o comando.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamentos, não feitos aqui:
      - Medir a próxima execução real com a regra nova.
      - O contexto da conversa tem mediana de 222 mil tokens por mensagem. Reduzir isso é outro assunto.


## 2. Doutrina, ligação e medição

- [x] 2.1 `agent-delegation`: o lote de comandos, o contrato dele e o que nunca entra
- [x] 2.2 `execute-backlog`: validação final e fechamento como lotes
- [x] 2.3 `claude/global/personal-rules.md` e `.github/backlog.yml`: a ligação de volta
- [x] 2.4 `measure.py --by-work`, com selftest, e o registro em `research/execution-routing/`
- [x] 2.5 README: o que muda para quem liga a distribuição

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

      A própria execução da #329 seguiu a regra nova. O lote de validação foi para um agente, com modelo e esforço na chamada:
      ```
      Agent(model: haiku, effort: low, 16 comandos) -> "| 12 | 0 | rite gate OK |" ... "No non-zero exit codes."
      python3 scripts/validate-skills.py, na conversa, para conferir a linha 2 -> "skills checked: 41   findings: 0"
      ```
      Custo do lote: US$ 0,0087 em 3 mensagens no Haiku. A parte `standard` foi para o Sonnet e custou US$ 0,28.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      16/16 comandos rodaram na ordem, e 16/16 voltaram com código de saída.
      Nenhuma escrita na árvore 1/1, nenhum commit ou push pelo agente 1/1. Parada numa falha não prevista: 0/0, nada falhou.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - A linha 2 voltou com a saída "(empty)": o validador termina com uma linha em branco, e o contrato pedia a última linha. A
        conferência na conversa mostrou o resultado certo.
      - A primeira versão do `--by-work` contava como operação a chamada que também grava arquivo, e dava 49%. Separada, a
        operação pura é 29%.
      - O lote de fechamento roda depois deste registro, porque ele inclui o commit. O resultado vai para a issue.
      - A parada numa falha não prevista não foi exercitada.
      - Nenhuma sessão nova carregou o plugin com este texto. A próxima execução real mostra se a regra é seguida.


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
