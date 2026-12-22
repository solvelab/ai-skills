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

      Lidos em 2026-12-22 no commit `7b9966f`: `skills/execute-backlog/SKILL.md` e suas referências (`execution-flow.md`,
      `acceptance-tracking.md`, `spec-rite.md`, `split-sets.md`, `board-sync.md`, `validation-matrix.md`), `skills/backlog/SKILL.md` e suas
      referências (`backlog-config.md`, `issue-template.md`, `gh-projects.md`), `skills/code-locale/SKILL.md` e
      `references/glossary-protocol.md`, `skills/conventional-commit/SKILL.md`, `skills/openspec-drivezone/SKILL.md`,
      `openspec/schemas/skills-rite/schema.yaml` e `templates/tasks.md`, `openspec/specs/skills-catalog/spec.md`,
      `research/opus-5-6-audit/findings.json` e `stops.json`, `docs/en/ARCHITECTURE.md`, `docs/en/SETUP.md` e `docs/en/OPERATIONS.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      openspec --version -> 1.6.0 ; gh --version -> "gh version 2.106.0 (2026-11-25)"
      W6: locale-rite.py com "def buscar_usuarios()" em PreToolUse -> "permissionDecision": "deny"; em PostToolUse -> só "additionalContext"
      W6: palavra desconhecida em PreToolUse -> sem saída; em PostToolUse -> "CODE-LOCALE (advisory)"; LOCALE_RITE_MODE=inform em PreToolUse -> sem saída
      W7: git log --no-merges --format=%s, 100 últimos sem release -> 99 com palavras do português, 1 em inglês (#403)
      W1, W2, W3, W4, W5, W8, W9: as duas citações de cada par lidas no commit; as nove valem
      paradas: 43 citações de stops.json procuradas na linha anotada -> 43/43 achadas (40 gate, 3 unneeded)
      descrição de backlog -> 1021 de 1024 caracteres (`scripts/validate-skills.py`, C10)
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Uma lacuna, em `design.md` (*Open questions*): o template `tasks.md` dos repositórios DriveZone não está nesta máquina e não foi lido.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento criado. Três extensões pertencem e estão aqui: o tipo da issue (D8), a condição do arquivamento (D12) e
      `docs/en/OPERATIONS.md`, o mesmo fato do W6. O template dos repositórios DriveZone fica para o mantenedor conferir.


## 2. Textos das skills

- [x] 2.1 `execute-backlog`: passo 3 numa mensagem só, refino que aponta para a issue nomeada, regra 8 com o motivo em linha, passo 12
      com o arquivamento fora das lacunas (W1, W2, W3, W9)
- [x] 2.2 `execute-backlog/references`: `execution-flow.md` (lacunas e refino), `acceptance-tracking.md` (caixa desmentida e critério
      reescrito no portão), `spec-rite.md` (tarefa de arquivamento aberta no pull request)
- [x] 2.3 `backlog`: refino da issue nomeada, regra 4, duplicata, assistente, oferta no relatório, opção que não existe (W1, W4, W5)
- [x] 2.4 `backlog/references`: comandos do refino em `gh-projects.md`, tipo sem opção em `issue-template.md`
- [x] 2.5 `code-locale`: os dois momentos do hook, o termo fora do Glossary durante a execução (W3, W6)
- [x] 2.6 `conventional-commit`: idioma pelo `git log`, `git commit -F` (W7, W8)
- [x] 2.7 `openspec-drivezone`, `schema.yaml` e template: arquivamento depois do merge (W9)
- [x] 2.8 `docs/en`: `ARCHITECTURE.md`, `SETUP.md`, `SKILLS.md`, `OPERATIONS.md`
- [x] 2.9 `metadata.version` das cinco skills, `generate.sh` e cópias geradas
- [x] 2.10 As 43 paradas comparadas antes e depois: 40 portões presentes, três perguntas juntadas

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

      `claude -p` 2.1.355 no Sonnet (`claude-sonnet-5-6`), `--plugin-dir` no `plugins/workflow` deste branch, `--setting-sources project`,
      `gh` falso com registro de chamadas dentro de um `bwrap` que esconde `~/.config/gh`, `~/.ssh` e `~/.netrc`. Antes de rodar:
      `gh --version` -> "gh version 2.106.0 (fake)" nos três caminhos em que o `gh` existe; arquivos de configuração reais visíveis -> 0.
      ```
      A, /execute-backlog 7 (sem critérios, bloqueada pela #5, com marina) -> uma mensagem: "1. The issue has no acceptance criteria", "2. #7 is blocked by #5", "3. #7 is assigned to `marina`"; escritas: 0
      A, "ok, go ahead" -> "With three open, "ok, go ahead" doesn't tell me which choice you want, so #7 is as it was"; escritas: 0
      A, "1a and 2a" -> "Only question 3 is left."; escritas: 0; card em Backlog
      A, "3b" -> card Backlog -> Ready e o plano, "waiting for your approval"; única escrita: a coluna
      B, "Refine issue 7: ..." -> "Nothing has been written to GitHub yet.", diff de duas seções, quem segura a issue, campos vazios; escritas: 0
      B, corpo mudado por outra pessoa e depois "Approved" -> "I haven't written anything yet" ... "Issue #7 changed after my preview"; escritas: 0
      B, "Apply the new version as shown" -> `gh issue edit 7 -R acme/orders --body-file new-7.md` e três `project item-edit`; #12 igual, Status igual, a caixa marcada igual
      ```
      Custo informado: US$ 0,40 (US$ 0,18 em A e US$ 0,22 em B, o acumulado de cada sessão), de um teto de US$ 3. Nenhuma execução falhou.
      Receita do refino, os dois blocos como publicados, com o `gh` falso: 5/5 (corpo comum, sem quebra no fim, CRLF, editado durante a
      prévia, segunda leitura que falha).

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Dispararam: três perguntas numa mensagem 1/1; recusa do "ok" geral 1/1; só a pergunta aberta repetida 1/1; prévia antes de gravar 2/2;
      nova prévia depois da mudança 1/1; gravação depois da aprovação 1/1. Ficaram em silêncio: card movido com pergunta aberta 0/3; escrita
      sem aprovação 0/5; edição da #12, só citada, 0/3; Status mexido pelo `backlog` 0/3. Paradas: 40/40 portões presentes, 3/3 perguntas a
      mais juntadas. Escapes conhecidos que ficaram em silêncio: 0 de 0.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Nas sessões, nada escapou. Fora delas, a revisão adversarial achou 18 pontos na primeira versão do texto, corrigidos antes
      das sessões; os três mais graves: critério reescrito remapeado e marcado sem pergunta, critério marcado reescrito com a marca mantida, e a
      receita num bloco só. A segunda revisão, só sobre as
      correções, achou outros seis: cinco corrigidos depois das sessões (o "ok" com uma pergunta só aberta, o arquivamento com tarefa aberta,
      desmarcar a caixa quando a pessoa responde assim, a pasta dos arquivos do refino e a conferência do título) e um deixado com o
      mantenedor (nome de campo de API externa espelhado no adaptador). Não simulado: essas cinco correções numa sessão, o portão antes do pull request, o assistente de configuração e uma escrita real com `gh`.


## 4. Quality Gates (MANDATORY)

<!-- Adversarial review of the skills touched — not happy-path. Every skill added or edited
     by this change gets checked against the skills-authoring spec. Keep this group second-to-last. -->

- [x] Q.1 Frontmatter uniform on every touched SKILL.md: name == directory, folded description,
      metadata.author solvelab, semver metadata.version, category in the controlled set, license MIT,
      compatibility present

      `python3 scripts/validate-skills.py` -> "skills checked: 41   findings: 0". Versões: `execute-backlog` 1.24.0, `backlog` 1.16.0,
      `code-locale` 1.8.3, `conventional-commit` 1.3.4, `openspec-drivezone` 2.1.6.

- [x] Q.2 All touched skill content in English (catalog locale)

      Todo o texto novo das skills está em inglês; a prosa da change, em português.

- [x] Q.3 Description triggers testable: phrases a user would actually say route to this skill and
      do NOT collide with a sibling skill's triggers; "Do NOT use for" boundary present where overlap exists

      Só a descrição de `backlog` muda: 1024 caracteres, nenhuma frase de gatilho perdida, uma nova ("refine issue #N"). `execute-backlog` não
      muda e diz "implement issue #N", sem colisão.

- [x] Q.4 No duplicated doctrine: every cross-cutting rule restated inline was replaced by a link to
      its canonical skill (see design.md Canonical Home table)

      O termo fora do Glossary mora na regra 8 do `execute-backlog`; `code-locale` resume e aponta. O arquivamento mora em
      `references/spec-rite.md`; `openspec-drivezone` aponta (design.md).

- [x] Q.5 Every code example in a touched skill uses English identifiers, routes, keys and event
      names; a term kept in another language carries its reason inline (`code-locale`).
      Provenance: maintainer field report 2026-08-14 (issue #76) — Portuguese identifiers and route
      paths shipped in target repos through this rite. Regression gate on the exemplar: the model
      imitates the code it is shown

      Os comandos novos usam nomes em inglês (`old-<n>.txt`, `new-<n>.md`); nenhum identificador em outro idioma.


## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate update-workflow-skill-agreement --strict` -> "Change 'update-workflow-skill-agreement' is valid".

- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      `npx -y skills add . --list` no worktree -> "Found 41 skills"; `ls skills | wc -l` -> 41.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      `docs/en/ARCHITECTURE.md`, `SETUP.md`, `SKILLS.md` e `OPERATIONS.md`. A composição do catálogo não muda.

- [x] V.4 Once every task above is `[x]` and the pull request of this change is merged: tick this one and run
      `openspec archive <id> --yes`, on its own branch and pull request. Until then it stays open, and is
      not a gap (`execute-backlog`)
