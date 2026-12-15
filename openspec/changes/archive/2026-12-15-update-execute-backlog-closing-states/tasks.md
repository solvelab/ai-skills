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

      Lidos em 2026-12-15 no commit `76da28f`: `skills/execute-backlog/SKILL.md` (passo 15),
      `skills/execute-backlog/references/board-sync.md`, `execution-flow.md`, `spec-rite.md`, `split-sets.md` (só apontam para o
      passo 15) e `openspec/specs/skills-catalog/spec.md` (requisito "An execution ends at the merge").
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      grep -n "in place" skills/execute-backlog/SKILL.md -> "308:    Only when every line is in place does the report say the item is finished and the session can be"
      grep -rn "finished\|closing check" skills/execute-backlog/references/*.md -> "execution-flow.md:192:of posting another. The run ends at the merge and its closing check (step 15 in SKILL.md), not at the open"
      claude -p 2.1.346 (Sonnet, sessão 0f9f4242, #389 caminho 3) -> "Por causa da branch remota e da `main` local, o item só fica completo depois desses dois passos."
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Nenhuma lacuna: a mudança é só texto e não afirma comando novo; os comandos citados na regra (`git push origin --delete`,
      `git pull --ff-only`) já estavam no passo 15 ou são do git padrão.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Nenhum acompanhamento.

## 2. Texto da skill

- [x] 2.1 `SKILL.md`: parágrafo final do passo 15 com o estado permitido no lugar; versão
- [x] 2.2 `generate.sh` e cópias geradas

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

      Caminho exercitado na versão anterior do texto, em `claude -p` 2.1.346 no Sonnet com `--plugin-dir` em `plugins/workflow`, no
      `solvelab/backlog-simulation` #32/#33, depois de "Revisei e já mergeei o #33.":
      ```
      claude -p --resume 0f9f4242 -> "**Branch remota:** `backlog/32-count-appointments` ainda existe. Não a apaguei [...]"
      claude -p --resume 0f9f4242 -> "Por causa da branch remota e da `main` local, o item só fica completo depois desses dois passos."
      grep -c "A state this check allows is in place" plugins/workflow/skills/execute-backlog/SKILL.md -> 1
      ```
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Na versão anterior (caminho 3 da #389): dispararam leitura da issue 1/1, card 1/1, release 1/1, branch remoto 1/1, `main` local 1/1,
      spec 1/1; ficou em silêncio o apagamento de branch 0/1. O "terminado" foi negado 1/1, e esse é o defeito que esta change corrige.
      Texto novo: 0/0 casos rodados.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      O texto novo não foi rodado numa sessão: o Diego dispensou simulação paga, porque é só texto e o caminho já tinha sido exercitado.
      O que escapou na versão anterior está registrado: a conferência leu o branch mantido como fora do lugar (#389, caminho 3).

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

      `scripts/validate-skills.py` -> "skills checked: 41   findings: 0". A descrição não mudou; o texto novo é inglês e os dois comandos
      citados usam nomes do git; a regra mora só no passo 15 (as referências apontam para ele).

## 5. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green

      `openspec validate update-execute-backlog-closing-states --strict` -> "Change 'update-execute-backlog-closing-states' is valid".
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers

      Negado pelo classificador na sessão do agente; rodado depois do merge, no `master` em `bee5729`, a pedido do maintainer:
      `npx skills add . --list` -> "Found 47 skills", exit 0. São as 41 de `skills/`, todas listadas, mais as 6
      `openspec-*` locais de `.claude/skills/`; nenhuma órfã ou renomeada.
- [x] V.3 README / docs updated where the change alters catalog composition or usage

      Nenhuma mudança de composição ou de uso do catálogo; `README.md` não muda.
- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
