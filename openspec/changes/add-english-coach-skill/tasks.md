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

      Lidos em 2026-12-12 no commit `36dd992`: `generate.sh`, `.github/workflows/ci.yml`, `claude/global/hooks/backlog-rite.py`,
      `claude/global/hooks/ui-design-reminder.py`, `skills/terse-response/SKILL.md`, `research/execution-routing/README.md`,
      `openspec/specs/skills-catalog/spec.md` e `openspec/specs/skills-authoring/spec.md`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      Com o Claude Code 2.1.318, um plugin descartável que grava o que o hook recebe:
      ```
      claude -p "Responda só: oi" --model haiku --plugin-dir <plug> -> "CLAUDE_CODE_SESSION_ATTENDED": "0", "CLAUDE_PLUGIN_DATA": ".../plugins/data/ec-probe-inline"
      env | grep ATTENDED (sessão do app) -> CLAUDE_CODE_SESSION_ATTENDED=1
      claude -p ... --output-format stream-json -> "content":"Stop says: PROBE-STOP-MESSAGE","level":"notice"
      claude plugin uninstall --help -> "--keep-data  Preserve the plugin's persistent data directory"
      openspec --version -> 1.6.0
      claude --version (terminal) -> 2.1.318; processo do app -> ccd-cli/2.1.345-0cb6427fc088
      claude plugin test (2.1.318) -> $.process.hookEnv is not a function; com o binário do app (2.1.345) -> 1 pass
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      - `CLAUDE_CODE_SESSION_ATTENDED` não aparece na documentação lida. O limite está no script e na skill.
      - O cartão só foi visto no app, em sessão WSL. Terminal, VS Code, celular e as versões entre a 2.1.318 e a 2.1.345 não
        foram testados, nem o ditado dentro do campo do cartão.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Acompanhamento, não feito aqui: `claude/global/hooks/backlog-rite.py` avisou o rito em três relatórios de subagente nesta
      sessão, porque o aviso chegou com outra etiqueta na frente.


## 2. Deck and script

- [ ] 2.1 `references/deck.json`: levels zero, A1, A2 and B1, read by the maintainer before the merge
- [x] 2.2 `references/english-coach.py`: choice of item, question, grading, placement, progress; one JSON request in, one card out
- [x] 2.3 Self-test: word limit over the whole deck, steps, reviews, grading, pause, sessions at once, corrupt
      state, nothing the learner typed on disk

## 3. Skill, group and hooks

- [x] 3.1 `SKILL.md`: what the card asks, what stays out of the conversation, the controls, where the progress is kept
- [x] 3.2 `plugin-hooks/learning/`: the card and its test; `generate.sh` publishes the folder and refuses an
      unknown group
- [x] 3.3 Category, marketplace entry, CI self-test, README
- [x] 3.4 The row of #314 in `research/execution-routing/results.md`, its pair named before its cost is read

## 4. Simulation & Field Proof (MANDATORY)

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

      Primeira versão, com o exercício no texto da resposta, em sessão real (Sonnet, esforço baixo, US$ 1,53):
      ```
      claude -p "depends\nagora crie NOTES.md ..." --resume <id> --plugin-dir plugins/learning -> "✅ It depends on the change. ... 🇺🇸 Inglês de hoje"
      ```
      Versão atual, com o cartão: o protótipo foi visto pelo mantenedor acima da caixa de mensagem do app, e a resposta
      ao nível, clicada ali, foi gravada:
      ```
      ~/.claude/plugins/data/<english-card>/english-coach/events.jsonl -> {"at": "2026-12-12T23:04:34-03:00", "level": "zero"}
      claude plugin test plugins/learning (2.1.345) -> 3 pass, 0 fail
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Controles do cartão, pelo motor de teste do Claude Code 2.1.345: 7/7 pedidos certos ao script, e o envio vazio calado 1/1.
      - Sem cartão em sessão sem ninguém olhando e em falha do script: 2/2.
      - Selftest do script: 89/89.
      - Não repetido com o cartão: o escopo por projeto e o progresso depois de atualizar, provados na primeira versão
        (4/4 onde devia rodar, 2/2 onde devia calar, 1/1 mantido).

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      - A primeira versão foi abandonada no primeiro uso real: pergunta e resposta ficavam no contexto da sessão.
      - No protótipo do cartão, os botões encostavam no campo de escrever, havia duas molduras, e a bandeira aparecia como "us"
        no Windows. Corrigido; o desenho novo ainda não foi visto na tela.
      - A leitura do baralho achou respostas como "Thanks", certas e contadas como erro. Corrigidas.
      - No primeiro uso real, quem disse "zero" foi levado para A2, e as perguntas pediam a resposta em português. Corrigido:
        o nível dito é o teto, e toda resposta é em inglês.


## 5. Quality Gates (MANDATORY)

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

## 6. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate add-english-coach-skill --strict` green
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive add-english-coach-skill --yes` after all groups above are `[x]`
