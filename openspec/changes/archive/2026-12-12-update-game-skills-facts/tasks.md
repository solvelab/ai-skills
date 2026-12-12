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

      Lidos em 2026-12-12 no commit `0bb83a7`: os `SKILL.md` e as referências das seis skills. Na fonte do AssettoServer:
      `ACExtraConfiguration.cs`, `AiParams.cs`, `AiSplineLocator.cs`, `AiSlotFilter.cs`, `EntryCarManager.cs`,
      `ChatService.cs`. Na fonte do FiveM: `HttpScriptFunctions.cpp`, `HttpClient.cpp`, `ServerResources.cpp`,
      `scheduler.lua`.

- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      chaves de extra_cfg.yml ausentes na tag v0.0.55-pre25: master -> ['CSP', 'Logs'] ; este branch -> []
      EntryCarManager.cs:154 -> car.Client is { HasSentFirstUpdate: true } && car.Client != sender
      HttpScriptFunctions.cpp:157 -> options.timeoutNoResponse = 5000ms;
      commit a2a71bd1b (2025-06-24) -> feat(scripting/lua): remove 5.3 support
      Qmmands 5.0.2 com Autofac -> comando com parâmetro no construtor: True ; comando que lê Services: True
      ```

- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Não executado: FXServer e AssettoServer reais. Um FXServer local sem rede parou em "This server does not have a
      license key specified" antes de carregar recursos. A fonte do FiveM foi lida na `master` do repositório, não no commit
      fixado pela skill.

- [x] E.4 Scope check: this change does only what the proposal asked. Adjacent improvements noticed
      along the way are listed here as follow-ups, not performed

      Nenhum follow-up além da conferência do trecho de NUI num FXServer, que fica na issue #277 como critério não marcado.

## 2. Skills

- [x] 2.1 `skills/fivem-fallback/`: NUI por evento de rede, repetição em status `0`, corpo de erro no quarto argumento
- [x] 2.2 `skills/fivem-lua/SKILL.md`: `lua54`, rastreio de erro com caminho, `refresh` antes de `restart`
- [x] 2.3 `skills/assettoserver-ops/`: chaves que existem, `AI=Fixed`, pasta do `fast_lane`
- [x] 2.4 `skills/assettoserver-plugin/`: injeção, `BroadcastPacket`, cultura invariante
- [x] 2.5 `skills/assettoserver-csp-lua/SKILL.md`: o que `withoutIO` limita
- [x] 2.6 `skills/bug-hunter/references/track-dotnet-plugin.md`: regra da casa separada do limite do host
- [x] 2.7 Contagens de "Verified against" atualizadas e wrappers regenerados com `generate.sh`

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

      Os blocos Lua publicados rodaram em Lua 5.4 com cliente e servidor em runtimes separados, cada um só com as funções que
      o seu lado tem. É uma simulação do runtime, não o jogo:
      ```
      lua_game.py <skills da master> -> RESULT 4/8
      lua_game.py <skills deste branch> -> RESULT 8/8
      ```

- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      - Cliente HTTP: sem resposta e depois 200, sem resposta até o limite, 5xx até o limite, 4xx, corpo do 4xx. 5/5.
      - NUI: backend saudável, backend com erro, resposta perdida. 3/3.
      - Sintaxe: 13 de 14 blocos Lua carregam; o 14º é um trecho marcado como `excerpt`.
      - Chaves citadas de `extra_cfg.yml`: 21/21 existem na tag.

- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      O trecho de NUI não rodou num FXServer real: falta uma chave de licença. Nenhum comando de chat foi executado no
      AssettoServer.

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

      `npx -y skills add <worktree> --list` -> `Found 40 skills`.

- [x] V.3 README / docs updated where the change alters catalog composition or usage

      README não descreve esses fatos; nada a mudar.

- [x] V.4 `openspec archive <id> --yes` after all groups above are `[x]`

      Depois do merge do #286 (`c122507`): `openspec archive update-game-skills-facts --yes` ->
      `skills-catalog: update` / `Totals: + 1, ~ 0, - 0, → 0` / arquivada como `2026-12-12-update-game-skills-facts`.
