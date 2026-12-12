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

      Lidos em 2026-12-12 no commit `8d5a442`: `skills/agent-delegation/SKILL.md`, `skills/execute-backlog/SKILL.md`,
      `skills/execute-backlog/references/execution-flow.md`, `skills/execute-backlog/references/move-card.py`,
      `skills/backlog/SKILL.md`, `skills/backlog/references/backlog-config.md`, `skills/backlog/references/issue-template.md`,
      `claude/global/personal-rules.md`, `openspec/specs/skills-catalog/spec.md` e `.github/workflows/ci.yml`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Páginas oficiais baixadas em 2026-12-12, com o Claude Code 2.1.318 instalado:
      ```
      curl -sSL https://code.claude.com/docs/en/sub-agents.md -> "The per-invocation `model` parameter ... takes a model alias, not a full model ID or `inherit`"
      curl -sSL https://code.claude.com/docs/en/sub-agents.md -> "The per-invocation parameter requires Claude Code v2.1.292 or later"
      curl -sSL https://platform.claude.com/docs/en/about-claude/pricing.md -> "| Claude Opus 5.5 | $4 / MTok | $5 / MTok | $8 / MTok | $0.20 / MTok"
      claude --version -> 2.1.318 (Claude Code)
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      - O ganho real não foi medido: depende de 3 execuções reais, depois desta mudança.
      - O peso de cada modelo no limite da assinatura não aparece na documentação lida.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamentos, não feitos aqui:
      - Os três agentes do catálogo declaram `model: inherit`. Fora do fluxo da issue, quem os chama sem modelo usa o da
        conversa, e a linha de base mostra 815 de 910 agentes chamados sem modelo.
      - A issue #317 dizia 97% do custo na conversa; a medição completa dá 62% no total e 95% na execução mediana.


## 2. Doutrina e fluxo

- [x] 2.1 `agent-delegation`: degraus, subida de degrau e quando a implementação pode ser delegada
- [x] 2.2 `execute-backlog`: plano com a distribuição, despacho, conferência e relatório
- [x] 2.3 `backlog`: seção *Execution profile* no template e chave `execution` na config
- [x] 2.4 `claude/global/personal-rules.md` e `.github/backlog.yml`: a ligação local
- [x] 2.5 README: o que muda para quem usa

## 2b. Medição

- [x] 2b.1 `research/execution-routing/measure.py`, com `--selftest`, e o passo no CI
- [x] 2b.2 Protocolo, linha de base e tabela para as 3 execuções reais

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

      Sessões reais com o plugin alterado, num repositório descartável, com `gh` falso e lista restrita de comandos:
      ```
      claude -p "/ai-skills-workflow:execute-backlog 3 ..." --model opus --plugin-dir plugins/workflow -> AGENT haiku low; AGENT haiku low; SEND "Slice 2 rejected once"; AGENT sonnet medium "Slice 2 escalated: report format"
      claude -p "/ai-skills-workflow:execute-backlog 2" --model fable --plugin-dir plugins/workflow -> "this loop runs on a model no tier maps to, so the item is one slice and is dispatched"
      ```
      Custo total: US$ 8,48. Registro completo em `research/execution-routing/results.md`.

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      No último teste de cada caso: 6/6 como esperado, com correções de texto entre eles. Despacharam 2/2 e 1/1 no plano (três partes com limite de confiança, parte reprovada duas
      vezes, issue pequena em Fable). Ficaram na conversa 2/2 (issue pequena em Opus, config sem `execution`). Subiu de
      degrau 1/1. Uma execução por caso.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - A subida de degrau falhou em 2 execuções: a regra estava só na referência, que a sessão não abriu. Foi para o passo.
      - A parte `strong` ficou na conversa na primeira execução, e a issue pequena foi despachada em Opus. Texto corrigido.
      - Um plano saiu sem a coluna do motivo. Corrigido no texto, e só o plano pequeno foi repetido depois.
      - A execução com a conversa em Fable parou no plano.
      - A revisão adversarial achou 8 pontos, corrigidos. As regras que ela acrescentou não foram exercitadas em sessão.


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
