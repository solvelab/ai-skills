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

      Lidos em 2026-12-14 no commit `faa3e46`: `skills/assettoserver-plugin/SKILL.md`, `skills/assettoserver-plugin/references/publish-pipeline.md`,
      `skills/fivem-nui-react/SKILL.md`, `skills/fivem-nui-react/references/` (listagem), `openspec/config.yaml`,
      `openspec/schemas/skills-rite/templates/`, `openspec/changes/archive/2026-09-05-update-assettoserver-plugin-runtime/` e
      `2026-12-14-update-hidden-blocker-reading/` (modelos de tom e evidência), `openspec/specs/skills-catalog/spec.md` (requisito
      "Game skills agree with the source of the project they describe"), `scripts/validate-skill-version.py`,
      `skills/execute-backlog/references/validation-matrix.md`. Fora do repositório, no mesmo dia: `AssettoServer.csproj`,
      `Directory.Packages.props`, `global.json`, `Plugins/Directory.Build.props` e `Plugins/SamplePlugin/` nos tags `v0.0.55-pre25` e
      `v0.0.55-pre49`; `Server/Plugin/*`, `Server/CSPServerScriptProvider.cs`, `Server/EntryCarManager.cs`, `Commands/*` nos dois tags.
- [x] E.2 Every external tool, CLI flag, config key, API name or version this change asserts was
      probed against the installed version; the command and a fragment of its output are recorded

      ```
      npm view vite dist-tags.latest ; npm view terser dist-tags.latest   -> 8.4.2 ; 5.51.4
      npm install --save-exact vite@8.4.2 terser@5.51.4 ; npx vite --version   -> vite/8.4.2 linux-x64 node-v26.0.0
      vite build (base './', terser, drop_console, rollup names assets/[name].[ext])
        -> dist/index.html, dist/assets/index.css, dist/assets/index.js
        -> <script type="module" crossorigin src="./assets/index.js">  <link rel="stylesheet" crossorigin href="./assets/index.css">
      grep -c console dist/assets/index.js (drop_console true)  -> 0 ; controle drop_console false -> console.log, console.warn presentes
      git ls-remote --tags origin 'v0.0.5*' | sort -V | tail -1 -> v0.0.55-pre49 ; gh api compare v0.0.55-pre25...v0.0.55-pre49 -> ahead_by 130
      git show v0.0.55-pre49:AssettoServer/AssettoServer.csproj -> <TargetFramework>net11.0</TargetFramework> ; global.json -> "version": "11.0.0", "allowPrerelease": true
      Directory.Packages.props @ pre49 -> Autofac 9.3.4, Serilog 4.4.0, Qmmands 5.0.2, YamlDotNet 18.1.0  (pre25: net9.0, Autofac 8.2.0, Serilog 4.2.0)
      docker run --rm sdk:9.0 dotnet --version -> 9.0.321 ; sdk:11.0 -> 11.0.101
      pre25 / sdk:9.0: build upstream Release -> 0 Error(s); publish -> "ProbePlugin -> .../artifacts/plugins/ProbePlugin/", exit 0
      pre49 / sdk:11.0: build upstream Release -> 0 Error(s), 0 Warning(s)
      pre49 publish exactly as the skill writes (-p:TargetFramework=net11.0, csproj default net9.0)
        -> error NU1201: Project AssettoServer is not compatible with net9.0 (.NETCoreApp,Version=v9.0). Project AssettoServer supports: net11.0
      CONTROL pre25 / sdk:9.0 with csproj default net8.0 and -p:TargetFramework=net9.0
        -> error NU1201: Project AssettoServer is not compatible with net8.0 ... supports: net9.0
      pre49 dotnet restore -p:TargetFramework=net11.0 ; dotnet publish --no-restore -p:TargetFramework=net11.0 -> exit 0, ProbePlugin.dll .deps.json .runtimeconfig.json
        runtimeconfig "tfm": "net11.0"; the env var TargetFramework=net11.0 without -p also published
      shallow clone (--depth 1) build -> Nerdbank.GitVersioning ... "Shallow clone lacks the objects required to calculate version height"; after git fetch --unshallow -> build ok
      published DLL, System.Reflection.Metadata: type refs 54 in both; System.Threading.Lock, AssettoServer.Commands.ACModuleBase,
        AssettoServer.Server.Plugin.AssettoServerModule`1, AssettoServer.Shared.Network.Packets.Shared.ChatMessage present in both;
        asmref pre25: System.Runtime 9.0.0.0, Autofac 8.2.0.0, YamlDotNet 16.0.0.0 ; pre49: System.Runtime 11.0.0.0, Autofac 9.3.4.0, YamlDotNet 18.0.0.0 ; Qmmands 5.0.2.0 in both
      command-runtime (real Qmmands CommandService, FakeCommandContext : BaseCommandContext(null!)), both tags
        -> dzping success=True replies=[pong] ; dzbroadcast(non-admin) success=False broadcasts=0 ; dzbroadcast(admin) success=True broadcasts=[message]
      host binary of each tag, plugin under <host dir>/plugins/ProbePlugin, cfg/extra_cfg.yml EnablePlugins: [ProbePlugin]
        pre25 -> [INF] AssettoServer 0.0.55+51d8d8a6e0 ... [INF] Loaded plugin ProbePlugin ; pre49 -> [INF] AssettoServer 0.0.55-pre49 ... [INF] Loaded plugin ProbePlugin
        both then stop: ConfigurationException: No data.acd found for abarth500
      test FXServer `FXServer-master v1.0.0.35245 linux` (GetConvar("version")), blocos extraídos da skill, serviço HTTP servido por um recurso
        mode=ok answers=1 ms=49 hits=1 {"ok":true,"data":{"item":1}}
        mode=flaky (503,503,200) answers=1 ms=150 hits=3 {"ok":true,"data":{"item":2}}
        mode=e422 answers=1 ms=50 hits=1 {"ok":false,"error":"unavailable"}
        mode=e500 answers=1 ms=501 hits=10 {"ok":false,"error":"unavailable"}
        mode=down (refused, port 1) answers=1 ms=501 hits=0, 10 attempts with StatusCode 0, {"ok":false,"error":"unavailable"}
        mode=hang (never responds) answers=1 ms=10020 {"ok":false,"error":"unavailable"}; only 2 attempts reached the service in about 55 s
      timeout: options.timeoutNoResponse = 5000ms em HttpScriptFunctions.cpp, conferido só no CurlXferInfo de HttpClient.cpp
        TCP que aceita e nunca responde -> ainda sem callback após 200 s ; responde em 8 s -> code=200 ms=8013 ; host que não resolve -> code=0 ms=51
        com SetTimeout(5000, resolve {resultCode=0}) após o PerformHttpRequest: mudo -> code=0 ms=5011 ; lento 8 s -> code=0 ms=5005, callback tardio em 8009 ms resolve de novo sem erro
      ```
- [x] E.3 Anything that could NOT be probed is written down as an open question (design.md, or here
      when there is no design.md) — never stated as fact, never filled with a plausible substitute

      Lacunas: (1) a metade do cliente do jogo do `fivem-fallback`: `RegisterNUICallback`, `TriggerServerEvent` e `TriggerClientEvent` foram
      substituídos por eventos locais no test FXServer, e a issue deixa testes dentro do cliente fora de escopo; (2) um comando de chat executado no jogo, nos dois tags (os servidores param no conteúdo ausente logo
      depois de `Loaded plugin`, então a resolução do `ProbePluginHostedService` pelo Autofac não foi observada); (3) a imagem do DriveZone
      não foi aberta nesta rodada, e a afirmação da skill de que ela roda `pre25` vem do change `update-assettoserver-plugin-runtime`,
      não de uma leitura de hoje; (4) por que o restore implícito do `dotnet publish` perde `-p:TargetFramework`: o sintoma está
      medido em dois SDKs, a causa não foi lida no código do SDK; (5) os projetos de teste unitário (xunit) e de bug-hunter com Cecil da
      skill não foram compilados, só o de command-runtime, escrito como console; (6) só o RID `linux-x64`; (7) a regra de deploy `dist/`
      como `ui_page` do `fivem-nui-react`, que pede um fxmanifest.
- [x] E.4 Scope check: this change does what the proposal asked and what belongs to it, and nothing else.
      Only unrelated findings are listed here as follow-ups, not performed (`execute-backlog`)

      Acompanhamentos, não executados: `assettoserver-ops`, `assettoserver-csp-lua` e
      `bug-hunter/references/track-dotnet-plugin.md` citam `v0.0.55-pre25`, e as citações seguem corretas porque o pin não se move (nenhuma
      ação); `AddScript(Stream, ...)` descarta o stream em `pre49` (lido no
      diff, não rodado); `IAssettoServerAutostart` removida em `pre49`; troca da política de nome snake_case do arquivo de configuração
      (lida no diff, não medida); NuGet avisa de vulnerabilidades do `Scriban 6.0.0` ao restaurar `pre25`, dependência do upstream.

## 2. fivem-nui-react

- [x] 2.1 `fivem-nui-react/SKILL.md`: bloco `Verified against` com `vite 8.4.2` e `terser 5.51.4`, o que cada regra produziu e a data; a
      regra de deploy (`dist/` como `ui_page`) dita como não exercitada; `metadata.version` 1.0.2 para 1.0.3

## 3. assettoserver-plugin

- [x] 3.1 `assettoserver-plugin/SKILL.md`: seção datada com o resultado em `v0.0.55-pre49` (TFM `net11.0`, SDK 11.0.101, pacotes, o que
      compilou, o que o host carregou, o que não foi provado) e o que mudou na superfície do plugin entre `pre25` e `pre49`; o pin e a
      imagem do DriveZone seguem como referência
- [x] 3.2 `assettoserver-plugin/SKILL.md` e `references/publish-pipeline.md`: restore explícito com `-p:TargetFramework` seguido de
      `publish --no-restore`, clone com histórico, imagem do SDK pelo TFM (`sdk:9.0` para `net9.0`, `sdk:11.0` para `net11.0`)
- [x] 3.3 `assettoserver-plugin/SKILL.md`: `metadata.version` 1.5.1 para 1.6.0

## 4. fivem-fallback

- [x] 4.1 `fivem-fallback/references/http-client-retry.md`: prazo por tentativa em `HttpRequest:call`, a frase do timeout corrigida, a
      tentativa abandonada que ainda pode chegar ao backend, com link para a regra de idempotência de `SKILL.md`
- [x] 4.2 `fivem-fallback/SKILL.md`: a frase "its 5 s timeout" corrigida e o bloco `Verified against` com o que rodou no test FXServer, o
      que foi substituído e o que segue sem prova; `metadata.version` 1.3.2 para 1.4.0
- [x] 4.3 A conta "10 tentativas a 5 s = 50 s" de `fivem-fallback` e de `backend-resilience` conferida com o prazo; `backend-resilience` não muda

## 5. Cópias geradas

- [x] 5.1 `bash generate.sh`; só as cópias das duas skills mudam

## 6. Simulation & Field Proof (MANDATORY)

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

      Cliente HTTP e ida e volta do NUI extraídos do arquivo já corrigido e carregados com `ensure` num FXServer de teste, `FXServer-master
      v1.0.0.35245 linux`, em 2026-12-14:

      ```
      ensure nuiprobe -> mode=ok answers=1 ms=50 hits=1 result={"ok":true,"data":{"item":1}}
                         mode=flaky answers=1 ms=151 hits=3 result={"ok":true,"data":{"item":2}}
                         mode=e422 answers=1 ms=51 hits=1 result={"ok":false,"error":"unavailable"}
                         mode=e500 answers=1 ms=499 hits=10 result={"ok":false,"error":"unavailable"}
                         mode=down answers=1 ms=501 result={"ok":false,"error":"unavailable"}
                         mode=hang answers=1 ms=10015 result={"ok":false,"error":"unavailable"}
      ```

      O `dotnet publish` do plugin de exemplo nos dois tags e o `vite build` estão em E.2.
- [x] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent

      Uma resposta só à tela: 6/6 modos. Repetiram até o limite de 10: 3/3 (`e500`, `down`, `hang`); repetiu até acertar: 1/1 (`flaky`, 3
      chamadas); não repetiu: 2/2 (`ok`, `e422`). Serviço mudo: sem o prazo, 0/1 callback em 200 s; com ele, 10/10 tentativas encerradas com
      status 0. O prazo que dispara depois de uma resposta já dada ficou em silêncio: 0 erros de script na rodada inteira.
- [x] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

      Das 10 tentativas no serviço mudo, só 8 chegaram a ele: a requisição abandonada mantém a conexão aberta. A causa do número 8 não foi
      lida no código; a referência diz o que foi medido. No lado do cliente, `RegisterNUICallback`, `TriggerServerEvent` e `TriggerClientEvent`
      foram substituídos, porque exigem o cliente do jogo.

## 7. Quality Gates (MANDATORY)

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

## 8. Validation & Closure (MANDATORY)

<!-- Always the last group. "Done" is verifiable, not an opinion. -->

- [x] V.1 `openspec validate <id> --strict` green
- [x] V.2 Catalog discovery intact: `npx skills add <repo> --list` finds every skill, expected count,
      no orphan/renamed leftovers
- [x] V.3 README / docs updated where the change alters catalog composition or usage
- [ ] V.4 `openspec archive <id> --yes` after all groups above are `[x]`
