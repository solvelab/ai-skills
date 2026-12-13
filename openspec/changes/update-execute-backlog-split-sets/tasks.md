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

      Lidos em 2026-12-13 no commit `44618ee`: `skills/execute-backlog/SKILL.md`,
      `skills/execute-backlog/references/board-sync.md`, `skills/execute-backlog/references/acceptance-tracking.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/execute-backlog/references/spec-rite.md`,
      `skills/execute-backlog/references/validation-matrix.md`, `skills/backlog/SKILL.md`,
      `skills/backlog/references/split-decision.md` e `openspec/specs/skills-catalog/spec.md`.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      gh --version -> "gh version 2.106.0 (2026-11-25)"
      gh issue view 10 --json blockedBy,parent,subIssues -> "parent":".../issues/9","parts":0
      a consulta de references/split-sets.md em solvelab/mydaily 101 -> "total": 8, "read": 8, parte 94 OPEN em "In progress"
      gh issue close 14 (única parte do 13), lido 41 s depois -> 13 "state":"OPEN", card em "Backlog"
      gh pr merge 19 com "Closes #17" e "Closes #15" (parte e pai) -> os dois CLOSED, card do pai em "Done"
      gh api orgs/solvelab/issue-fields -> opções em ordem alfabética: High, Low, Medium, Urgent
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacuna: a documentação do GitHub não diz o que acontece com o pai quando a última parte fecha; a regra se apoia na medição
      acima. Não provado: pai em outro repositório, dono de conta pessoal e conjunto com mais de 100 partes.
- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento, não feito aqui: o passo 2 e o `move-card.py` também não percebem um bloqueio que a conta não enxerga (o
      `totalCount` de `blockedBy` não o conta, só o `issueDependenciesSummary`). Já era assim antes desta change. E o `backlog` diz que
      duas partes usam só a ligação de bloqueio, sem a exceção da issue que já existe e vira o pai.

## 2. Conjunto dividido na skill

- [x] 2.1 `execute-backlog/references/split-sets.md`: consulta das partes, escolha da próxima, card do pai, fechamento do conjunto, item
      grande demais; linha de fechamento em `references/board-sync.md`
- [x] 2.2 `execute-backlog/SKILL.md`: leitura no passo 2, desvio para o pai, card nos passos 4 e 8, item grande demais, última parte, relatório
- [x] 2.3 `execute-backlog/references/acceptance-tracking.md`: exceção para os critérios do pai na última parte
- [x] 2.4 Versão da skill e cópias geradas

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

      Plugins `workflow` e `testing` desta branch, no repositório privado de simulação, com issues, pull requests e um quadro temporário
      reais. A skill rodou no Sonnet; os merges foram feitos à mão, entre as sessões.
      ```
      claude -p "/ai-skills-workflow:execute-backlog 9" --model sonnet --plugin-dir plugins/workflow --plugin-dir plugins/testing
        -> "It is a parent, so I don't plan it directly. I propose running **#10** first."
      claude -p "Approved ... Go all the way to the pull request" --resume <id>
        -> "It will close #10 only.", "#11 and #12 are both free, and #11 comes first in #9's order"
      claude -p "/ai-skills-workflow:execute-backlog 9" (com a primeira parte em revisão)
        -> "none of the parts of #9 is free to start. I didn't move any card"
      claude -p "Approved ..." (última parte) -> pull request com "Closes #12" e "Closes #9"; depois do merge, os dois fechados e em Done
      claude -p "/ai-skills-workflow:execute-backlog 23" (item com três resultados)
        -> "I stopped before planning: **#23 is really three separate deliveries.**"
      ```
      Seis execuções da skill de ponta a ponta ou até a pergunta, mais cinco paradas na primeira resposta, US$ 2,69 no total.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Pai lista as partes e propõe a certa 4/5 (5/5 depois da correção, em 2/2 repetições do caso que falhou); sem parte livre, para e não
      move card 1/1; card do pai junto com o da primeira parte 1/1 e deixado em paz na última 1/1; parte do meio fecha só ela 1/1;
      última parte fecha as duas 1/1; critério do pai sem prova, fecha só a parte 1/1; todas as partes fechadas, comando entregue e não executado 1/1; item grande demais para antes do
      plano 1/1; pedido de divisão aceito pelo `backlog` com a issue como pai 1/1; item L inteiro com a razão na prévia 1/1.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - Com várias partes livres, uma sessão trocou a consulta por leituras com `gh issue view`, que não trazem prioridade, e mostrou
        "none" em todas. O texto passou a dizer que nada substitui a consulta, e as duas repetições acertaram.
      - A lista REST das opções de prioridade vem em ordem alfabética. A consulta passou a trazer a posição de cada opção.
      - A revisão adversarial achou quinze pontos, e cinco deixariam o pai fechar sem dever. Uma segunda passada, só no diff da
        correção, achou mais seis. Todos foram corrigidos no texto ou na consulta, e o filtro passou em 10 de 10 dados fabricados (parte oculta, bloqueio oculto, dois quadros, sem quadro, neto aberto, dono em minúsculas).
      - Não simulado: pai em outro repositório, conjunto dentro de conjunto e parte criada com a última já em revisão.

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
