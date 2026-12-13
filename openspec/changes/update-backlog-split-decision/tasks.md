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

      Lidos em 2026-12-13 no commit `1204ee0`: `skills/backlog/SKILL.md`, `skills/backlog/references/issue-template.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/execute-backlog/references/spec-rite.md` e
      `openspec/specs/skills-catalog/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh project field-list 3 --owner solvelab --format json -> {"name":"Size","opts":["XS","S","M","L","XL"]}
      gh api graphql (itens do quadro com Size L ou XL e os PRs que os fecharam) -> 21 itens; 20 com "prs=1", o #314 com "prs=0"
      grep -rnE "step [0-9]+" skills/backlog -> 6 referências a passos numerados, 5 em SKILL.md e 1 em issue-template.md
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      O limite de seis partes foi decidido na issue, não medido, e o texto da skill diz isso. Fora ele, nenhuma lacuna.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento, não feito aqui: executar uma ideia dividida e fechar o pai é a #341.

## 2. Regra e prévia

- [x] 2.1 `references/split-decision.md`: resultados, quando dividir, quando não, ordem e exemplos resolvidos
- [x] 2.2 `SKILL.md`: passo novo antes da triagem do rito, com os passos seguintes renumerados
- [x] 2.3 `SKILL.md`: a prévia diz quantos itens e por quê, e a divisão abre com a sequência
- [x] 2.4 `issue-template.md`: referência ao passo e o motivo do L ou XL que fica inteiro
- [x] 2.5 Versão da skill e saídas geradas por `generate.sh`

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

      Duas sessões reais no Sonnet 5.5, com o plugin desta branch, num clone do repositório de simulação arquivado, paradas na prévia.
      ```
      claude -p "/ai-skills-workflow:backlog quero organizar melhor a clínica: ter o cadastro dos pacientes com telefone, não deixar
        marcar duas pessoas no mesmo horário, e saber no fim da semana quem faltou" --plugin-dir plugins/workflow
        -> três perguntas; respondidas com --resume
        -> "Divisão: uma issue principal e quatro partes, porque cadastro, bloqueio de horário e faltas servem separadamente"
        -> tabela com título, entrega, espera e Size; "As partes 2, 3 e 4 podem andar em paralelo."
      claude -p "/ai-skills-workflow:backlog quando a pessoa digita uma data inválida no comando, ele mostra uma lista vazia. Quero uma
        mensagem clara, com teste e o README atualizado" --plugin-dir plugins/workflow
        -> "Um item só: mensagem, teste e README são o mesmo resultado, cabem num PR."
      ```
      Custo: US$ 0,59 na ideia grande e US$ 0,26 na pequena.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Ideia grande dividida sem pedido 1/1, com sequência antes dos corpos 1/1. Ideia pequena mantida inteira 1/1. Bloqueio falso entre
      as partes paralelas: 0 em 3 pares. Partes de tamanho S 4/4. Issues criadas no GitHub: 0.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Um item L ou XL que fica inteiro não foi simulado: nenhuma das duas ideias chegou a esse tamanho.
      - Na ideia grande, a prévia deu os corpos completos como caminhos de arquivo, e não no texto. A regra de mostrar o corpo inteiro já
        existia e não mudou aqui.
      - Na ideia grande, as três perguntas não apareceram na primeira resposta. A sessão reconheceu a falha e as mostrou no topo da prévia.
      - Depois das sessões, uma frase do passo novo mudou: os passos 7 e 8 rodam por item, e a prévia continua uma só.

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

- [ ] V.1 `openspec validate <id> --strict` green
- [ ] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
