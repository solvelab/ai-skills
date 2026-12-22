---
name: assettoserver-plugin
description: >-
  Conventions for writing C#/.NET plugins for the AssettoServer runtime (compujuckel/AssettoServer,
  the CSP-aware Assetto Corsa dedicated server), distilled from a production DriveZone plugin. Use
  when creating or reviewing an AssettoServer plugin — AssettoServerModule entrypoint, plugin YAML
  config, Qmmands chat commands (ACModuleBase), ChatMessage packets, IHostedService lifecycle,
  calling an external backend from inside the runtime, or publishing for the plugin
  AssemblyLoadContext. Covers the house rules on command-module DI (the host supports it), the one
  host limit (System.Threading.Lock on net8.0 hosts only) and the bug-hunter gate that
  enforces them. Do NOT use for stock acServer
  configuration or server operation (that is assettoserver-ops), FiveM/CitizenFX resources (that is
  fivem-lua), or general .NET services.
metadata:
  author: solvelab
  version: 1.7.0
  category: assettoserver
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---

# AssettoServer plugin conventions

> **Verified against**: `AssettoServer v0.0.55-pre25` — the tag the DriveZone image
> `drivezone/assettoserver:local` runs (`./AssettoServer --version` → `AssettoServer
> 0.0.55+51d8d8a6e0`, commit `51d8d8a6`; the binary embeds `System.Private.CoreLib 9.0`). `git show v0.0.55-pre25:AssettoServer/AssettoServer.csproj` → `net9.0`,
> `Autofac 8.2.0`, `Serilog 4.2.0`, `Qmmands 5.0.2`. Probed on 2026-09-05: a minimal plugin
> (Autofac module + `ACModuleBase` command + `lock` on `System.Threading.Lock`) published against
> that tree in `mcr.microsoft.com/dotnet/sdk:9.0` (SDK 9.0.315) in 29 s — `.dll` + `.deps.json` +
> `.runtimeconfig.json` (`tfm net9.0`), no host assembly copied, type references include
> `System.Threading.Lock` and `AssettoServer.Commands.ACModuleBase` — and the DriveZone image
> loaded it: `[INF] Loaded plugin ProbePlugin` before the server stopped on missing game content.
> Probed on 2026-12-12: with `Qmmands 5.0.2` and an Autofac container as the context's provider, a
> command with a constructor parameter and a command reading `Context.Services` both ran, outside the
> game server.
> Not probed: a chat command executed in game; the plugin-facing diff below is read from the
> source, not exercised. Pinned to `v0.0.54` (`net8.0`) until this date — the
> `System.Threading.Lock` row below carries that host range.

Distilled from a production plugin (DriveZone.AssettoServer.Plugin) that survived real
AssettoServer runtime incompatibilities. Prescriptive: follow these unless the project documents a
deliberate exception. The upstream host is `compujuckel/AssettoServer` — a CSP-aware replacement
for the stock `acServer` with a .NET plugin loader (`EnablePlugins:` in `extra_cfg.yml`).

## The two-contract rule (version pinning)

Pinning is the build-time form of the general rule that your memory of an API is dated and the
installed version wins: `verify-before-claiming`.

The plugin is loaded by AssettoServer's `AssemblyLoadContext` into a specific runtime release. It
MUST be compiled against the upstream **source checkout at the exact tag matching that runtime**
(runtime `0.0.55+51d8d8a6e0` ↔ upstream tag `v0.0.55-pre25`; the DriveZone image reports the
former, the clone's `git describe` the latter). Anything else is undefined behavior at load time.

Encode this in the build, don't rely on discipline:

- Do NOT hardcode the TFM — inherit it from upstream, and write **no `<TargetFramework>` in the plugin
  csproj, not even as a fallback**. A fallback is used exactly when detection failed, which is when you
  can least afford a guess, and it can fail in silence: a `net11.0` fallback against a `net9.0` host
  published with exit 0 and a DLL for the wrong runtime (measured on SDK 11.0.101). Upstream
  **v0.0.55-pre25 targets `net9.0`** (read from its `AssettoServer.csproj` at that tag); `v0.0.54`
  targeted `net8.0`. Upstream's own plugins (`SamplePlugin.csproj`) hardcode `net9.0`; this rule is
  stricter on purpose. In the publish script detect the real one:
  `awk -F'[><]' '/<TargetFramework>/{print $3; exit}' "$ASSETTOSERVER_SOURCE_DIR/AssettoServer/AssettoServer.csproj"`,
  then pass `-p:TargetFramework="$target_framework"` to an explicit `dotnet restore` and to
  `dotnet publish --no-restore`. Passing it to `dotnet publish` alone stops at the implicit restore,
  which does not receive the property (measured on SDK 9.0.321 and 11.0.101). The checkout must keep its
  history: a `--depth 1` clone stops the host build with
  `Shallow clone lacks the objects required to calculate version height` (Nerdbank.GitVersioning), so
  `git fetch --unshallow` after cloning a tag.
- An IDE passes no TFM, so the project does not build there until you give it by hand: start the IDE, or
  a plain `dotnet build`, with `TargetFramework=net9.0` (the host's value) in the environment. A test
  project that references the plugin needs that variable too; there `-p:` is not enough. A
  `<Plugin>.csproj.user` file does not work, it is read too late. All three measured with `dotnet build` on
  SDK 9.0.321; no IDE was opened.
- Add an MSBuild guard target that hard-errors before Restore/Build/Publish when the upstream
  checkout is missing or the TFM was not detected (without it the SDK stops with `NETSDK1013`, which
  does not say what to do):

```xml
<Target Name="ValidateAssettoServerSourceDir" BeforeTargets="Restore;Build;Publish">
  <Error Condition="'$(AssettoServerSourceDir)' == ''"
         Text="Set -p:AssettoServerSourceDir=... or export ASSETTOSERVER_SOURCE_DIR." />
  <Error Condition="!Exists('$(AssettoServerSourceDir)/AssettoServer/AssettoServer.csproj')"
         Text="AssettoServer.csproj not found under $(AssettoServerSourceDir)." />
  <Error Condition="'$(TargetFramework)' == ''"
         Text="TargetFramework was not detected. Read it from AssettoServer.csproj and pass -p:TargetFramework=... to 'dotnet restore', then to 'dotnet publish --no-restore'." />
</Target>
```

- Reference the host as ProjectReference with `<Private>false</Private>` +
  `<ExcludeAssets>runtime</ExcludeAssets>`: compile against `AssettoServer` and
  `AssettoServer.Shared`, never copy them into the plugin output — the runtime already has them.

## Bootstrap — Autofac module + hosted service

The entrypoint is a class deriving `AssettoServerModule<TConfig>`; the generic parameter is your
YAML config class, deserialized and DI-provided by the host. Register services `SingleInstance`;
do lifecycle work in an `IHostedService`:

```csharp
public sealed class MyPluginModule : AssettoServerModule<MyPluginConfiguration>
{
    protected override void Load(ContainerBuilder builder)
    {
        builder.RegisterType<MyFeatureService>().AsSelf().SingleInstance();
        builder.RegisterType<MyPluginHostedService>()
            .AsSelf().As<IHostedService>().SingleInstance();
    }
}
```

Subscribe host events in `StartAsync`, unsubscribe in `StopAsync`
(`_entryCarManager.ClientConnected += OnClientConnected;`).

## Configuration — YAML POCO, everything disabled by default

- Plain POCO with `[YamlMember(Description = "...")]` on every property and
  `[UsedImplicitly(ImplicitUseKindFlags.Assign, ImplicitUseTargetFlags.WithMembers)]` on the class.
  The host loads it from `cfg/plugin_<snake_case_name>_cfg.yml`.
- **Every feature flag defaults to `false`** (`BackendEnabled = false`, `*Enabled = false`).
  Copying the DLL to a server must never cause visible behavior — enabling is an explicit config
  act, and rollback is "remove the plugin from `EnablePlugins`".
- Timeouts/cooldowns get small safe defaults (timeout 2 s, cooldown 30 s) described in the
  `YamlMember` text — the YAML file is the operator's documentation.
- Keep a best-effort fallback loader for the DI-less path (see forbidden constructs below): probe a
  fixed candidate path list (`/assetto/server/cfg`, `AppContext.BaseDirectory`, cwd), parse flat
  `key: value` lines with `nameof(...)` cases, strip inline `#` comments, and return safe defaults
  on ANY failure. Never let config parsing take the server down.

## Chat & lifecycle

- Send chat only after `ACTcpClient.FirstUpdateSent`, never on `ClientConnected` — at connect time
  the client cannot render chat yet. Subscribe per client, then unsubscribe inside the handler.
- A chat line is a CSP packet: `new ChatMessage { SessionId = 255, Message = ... }` (255 = server),
  sent with `sender.SendPacket(message)` (one client) or `_entryCarManager.BroadcastPacket(message)`
  (everyone). The optional second argument EXCLUDES a client: `BroadcastPacket(message, sender)`
  reaches everyone but the sender (`EntryCarManager.cs`, `car.Client != sender`).
- One-shot broadcasts are guarded with `Interlocked.Exchange(ref _sent, 1)`; per-player throttles
  use a `ConcurrentDictionary<ulong, DateTimeOffset>` keyed by `sender.Guid`.
- Player identity is `Client.Guid` — the real Steam ID. Skip players with `Guid == 0`.

## Commands — Qmmands ACModuleBase

```csharp
public class MyPluginCommandModule : ACModuleBase
{
    [Command("dzping")]
    public void Ping() => Reply("pong");                 // to the caller only

    [Command("dzbroadcast"), RequireAdmin]
    public void Announce() => Broadcast("message");      // to everyone
}
```

- Admin gate is the `[RequireAdmin]` attribute — never roll your own.
- Multi-line replies: loop `Reply(line)` per line; the backend response is pre-shaped into a
  `Lines` list by the service, the command stays dumb.

## Forbidden constructs (one host limit, two house rules)

All three compile fine; enforce the ones you keep with the bug-hunter gate below. Only the third is a
host limit. The first two are a house rule of the production plugin, which reports crashing on them
without a recorded cause — the host itself supports both. `Qmmands 5.0.2` resolves a module's constructor
parameters from `CommandContext.Services` (`Utilities.CreateProviderConstructor`), AssettoServer
passes its container into that context, its own `[RequireAdmin]` reads `Services`, and upstream
plugins inject this way at both `v0.0.54` and `v0.0.55-pre25` (`VotingCommandModule`,
`ReportCommandModule`, `RaceCommandModule`). For a new plugin, try constructor injection on the real
runtime first; take the accessor bridge only if it reproduces the crash.

Every row names the host range it holds for. A row whose reason is a version fact expires with the
pin: the `System.Threading.Lock` ban held for `v0.0.54` (`net8.0`) and was lifted on 2026-09-05, when
the pin moved to `v0.0.55-pre25` (`net9.0`) and a plugin using the type published and loaded there
(block above). Scope the matching Cecil assert to the detected TFM instead of asserting it
unconditionally (`bug-hunter`, dotnet track).

| Forbidden | Why | Host range | Do instead |
|---|---|---|---|
| `CommandContext.Services` (`get_Services()`) | crashed at command execution in the production plugin, cause not recorded | house rule, not a host limit | static accessor bridge (below) |
| Command-module constructor with parameters | same crash: Qmmands fills the parameters from `Services` | house rule, not a host limit | parameterless ctor + accessor |
| `System.Threading.Lock` (C# 13 `lock` on `Lock`) | the type ships in **.NET 9**; a `net8.0` host has no such type at load time | **only** hosts on `v0.0.54` / `net8.0`; allowed on `v0.0.55-pre25` / `net9.0` | on a `net8.0` host: `private readonly object _lock = new();` |

**Static accessor bridge** — how the production plugin gets services into command modules: the
`IHostedService` publishes DI-built singletons into static accessors at `StartAsync`
(`MyServiceAccessor.Set(_service)`); the command calls
`MyServiceAccessor.GetOrCreateFromLocalConfiguration()`, which returns the DI instance or — if DI
never ran — builds one from the fallback YAML loader. All accessor state behind a `lock` — on a
`System.Threading.Lock` on the `net9.0` host, on a plain `object` only where a `net8.0` host must
still load the plugin.

## What moved between v0.0.54 and v0.0.55-pre25 (plugin-facing)

Read from `git diff v0.0.54 v0.0.55-pre25 -- AssettoServer/Server/Plugin AssettoServer/Commands
AssettoServer/Server/CSPServerScriptProvider.cs` on 2026-09-05 (7 files, +118/−42). Only what a plugin
author hits:

- `AssettoServerModule` gained `virtual object? ReferenceConfiguration` and
  `virtual void Configure(IApplicationBuilder app, IWebHostEnvironment env)`; the generic form is
  now `AssettoServerModule<TConfig> where TConfig : new()` and returns `new TConfig()` as the
  reference configuration — your YAML POCO needs a parameterless constructor.
- `LoadedPlugin` is built with `required init` properties and carries `Directory` plus the derived
  file names `plugin_<snake_case>_cfg.yml`, `plugin_<snake_case>_cfg.schema.json` and
  `plugin_<snake_case>_cfg.reference.yml` (`Configuration` in the type name is shortened to `Cfg`).
  `ACPluginLoader.LoadPlugins` and `ScanDirectory` are no longer public — do not call the loader.
- `RequireAdminAttribute` now checks `BaseCommandContext { IsAdministrator: true }` instead of
  matching `RconCommandContext` / `ChatCommandContext`; a fake context in command-runtime tests
  sets `IsAdministrator`.
- `CSPServerScriptProvider` gained a constructor parameter and `OnExtraOptionsSending`; the three
  `AddScript` overloads and `AddScriptFile` kept their signatures.
- `ACModuleBase` did not change.

## Checked against the newest tag: v0.0.55-pre49 (2026-12-14)

The reference above stays `v0.0.55-pre25`, the tag the DriveZone image runs. Publish for
the TFM of the host you deploy to: a `net11.0` plugin on that `net9.0` image was not tried. The example of this skill was also built
against upstream's newest tag, `v0.0.55-pre49` (commit `563a17ff`, 130 commits after `pre25`), in
`mcr.microsoft.com/dotnet/sdk:11.0` (SDK 11.0.101), with `pre25` in `sdk:9.0` (9.0.321) as the control.
The plugin used every API this skill teaches: module, YAML configuration, command with and without
`[RequireAdmin]`, hosted service, `ChatMessage` with `SendPacket` and `BroadcastPacket(message,
sender)`, `FirstUpdateSent`, `CSPServerScriptProvider.AddScript(string, ...)`,
`RegisterOnlineEvent<T>` and `System.Threading.Lock`.

- **Compiles and publishes on both tags**: the three-file publish triple, no host assembly copied,
  `"tfm": "net9.0"` at `pre25` and `"net11.0"` at `pre49`. Nothing the skill teaches stopped compiling.
- **TFM and SDK moved**: upstream `AssettoServer.csproj` targets `net11.0`, `global.json` pins SDK
  `11.0.0` with `allowPrerelease`, the host references come from `Directory.Packages.props`
  (`Autofac 9.3.4`, `Serilog 4.4.0`, `Qmmands 5.0.2`, `YamlDotNet 18.1.0`; `pre25` had `Autofac 8.2.0`,
  `Serilog 4.2.0`). The published DLL references `System.Runtime 11.0.0.0`, `Autofac 9.3.4.0` and
  `YamlDotNet 18.0.0.0`; `Qmmands 5.0.2.0` is the same. The host build lands in
  `bin/Release/net11.0/linux-x64` and the plugin publish gains a `runtimes/` folder.
- **One failure, not caused by the tag**: the publish step of the two-contract rule, fixed above.
- **Command runtime**: a real `Qmmands.CommandService` with a `BaseCommandContext` fake ran
  `dzping` (reply `pong`), `dzbroadcast` refused for a non-admin and accepted for an admin, identically
  at both tags.
- **Host load**: each tag's own host binary with the published plugin enabled logged
  `Loaded plugin ProbePlugin` and then stopped on `No data.acd found for abarth500` (no game content).
- **Read from the diff, not run**: `AddScript(Stream, ...)` gained `leaveOpen = false` and now
  disposes the stream (the string overload, the one taught here, is unchanged);
  `IAssettoServerAutostart` was removed; `plugin_<snake_case>_cfg.yml` naming moved from Newtonsoft's
  `SnakeCaseNamingStrategy` to `JsonNamingPolicy.SnakeCaseLower`, equivalence for names with
  acronyms not measured.
- **Not probed**: a chat command executed in game; the container resolving the hosted service in the
  real host (the server stops on content first); the unit-test and Cecil bug-hunter projects; any
  runtime identifier other than `linux-x64`.

## Calling an external backend from inside the runtime

The game loop is sacred: a chat command must never block or crash the server. The production
doctrine (sibling of the `backend-resilience` skill, adapted to this runtime):

- **Guard order before any I/O**: feature disabled → backend disabled → (identity missing) →
  cooldown active → only then fetch. Each guard returns its own constant chat message.
- **Mark the cooldown BEFORE the request** (`MarkCooldown(); ... await Fetch...`), so a failing
  backend is throttled exactly like a healthy one. Global features use one timestamp under a lock;
  per-player features use a `ConcurrentDictionary<string, DateTimeOffset>`.
- **Short timeout (default 2 s), NO retries, no queues.** A miss shows "temporarily unavailable";
  the next attempt after cooldown is the retry.
- Timeout via `CancellationTokenSource(timeout)` linked to the caller token;
  `catch (OperationCanceledException) when (!cancellationToken.IsCancellationRequested)` = timeout.
- Inject `TimeProvider` (defaults to `TimeProvider.System`) so cooldowns are testable with a fake.
- **Dual transport**: accept an optional `HttpMessageHandler` through an `internal` constructor —
  when injected (tests) use `HttpClient`; when `null` (real runtime) shell out to `/usr/bin/curl`
  (`--silent --show-error --fail --max-time N --connect-timeout N`, response to a GUID temp file,
  `WaitForExit(timeout)` + `Kill()` fallback, quote/escape URL and token). `HttpClient` has proven
  unreliable inside the AssettoServer runtime; curl is the battle-tested path. Reject non-`http://`
  URLs explicitly.
- **No JSON library.** The production plugin has zero references to `System.Text.Json` or
  Newtonsoft — same assembly-loading risk family as the forbidden constructs. Parse payloads with
  small hand-rolled string scanners (`ReadJsonString`/`ReadJsonInt` helpers, `int.TryParse` with
  `CultureInfo.InvariantCulture`) that throw `FormatException` naming the missing field; tolerate
  `null` where the API allows it (`"top_crasher": null`).
- **Three outcomes, three chat messages** — never collapse failures into one reply: timeout or
  HTTP failure → "temporarily unavailable"; response received but payload malformed
  (`FormatException`) → "invalid data"; HTTP 404 where absence is meaningful → a dedicated typed
  exception (`...ProfileNotFoundException`) → "not found". Not-found is a normal outcome — log it
  `Information`; keep `Warning` for real failures.
- When 404 matters, the curl path must NOT use `--fail` (it eats the status): send the body to
  the temp file and `--write-out "%{http_code}"` to stdout, then branch — `404` → typed
  not-found, any other non-`200` → `HttpRequestException`. Features where 404 can't happen keep
  the plain `--fail` form.
- **Clamp config numbers at the point of use**: `Math.Max(seconds, 0)` when materializing a
  `TimeSpan`, `Math.Max(timeoutSeconds, 1)` for curl `--max-time`/`--connect-timeout`. A nonsense
  YAML value must degrade to a safe one, never throw.
- Auth is a single optional header (e.g. `X-Drivezone-Token`), added only when non-empty. The real
  token lives in the operational repo's git-ignored `cfg/`, never in the plugin repo (the validate
  script secret-scans for `password|token|secret` assignments).
- Sort/limit/tie-break API data **client-side** in the service; over-fetch
  (`Math.Max(limit, 10)`) then trim, so display rules don't depend on backend ordering.

## Serving CSP Lua scripts (configValues + packets)

The plugin can push Lua overlays to every client via `CSPServerScriptProvider.AddScript(script,
debugFilename, configValues)`. The client side of those scripts is `assettoserver-csp-lua`; the
traps below live on THIS side of the boundary:

- **Format every `double` in configValues with `InvariantCulture` yourself.** The provider
  serializes each value with `value.ToString()` — culture-sensitive. The stock host is safe whatever
  `LANG` says: `AssettoServer.csproj` sets `InvariantGlobalization=true` at `v0.0.54` and
  `v0.0.55-pre25`. The trap is any process without that switch — a unit-test run on a pt-BR machine,
  a custom host — where `0.7` becomes `"0,7"`, CSP fails to parse it, and the script silently falls
  back to its Lua defaults. The helper costs one line, so use it for every decimal:

  ```csharp
  private static string Decimal(double value) => value.ToString(CultureInfo.InvariantCulture);
  // ["soundVolume"] = Decimal(configuration.SoundVolume),
  ```

- **The flat fallback config loader needs a `case` per property — enforce it with a test, not
  memory.** Commands read config through the DI-less fallback parser (see the static accessor
  bridge above); a property without a `case` silently keeps its default, so the command lies
  ("feature disabled") while the DI path works. This class of bug recurs; kill it with a
  reflection guard that iterates EVERY config property, feeds the parser a YAML line with a
  non-default probe value, and asserts the property changed — then prove the guard works by
  removing one `case` and watching it fail with the property's name.

- **OnlineEvent packet authoring:** server→client pushes need no registration — build the packet
  and `client.SendPacket(packet)`. Client→server packets must be registered via
  `CSPClientMessageTypeManager.RegisterOnlineEvent<TPacket>((client, packet) => ...)`; handlers run
  on the network receive path — hand off to `Task.Run`, never block, never let an exception escape.
  **Never name a packet field `key`**: on the Lua side it collides with the `ac.StructItem.key`
  layout mechanism and the packet is silently never delivered, while every static parity gate
  passes.

## Publish shape (what the plugin loader expects)

```xml
<EnableDynamicLoading>true</EnableDynamicLoading>
<SelfContained>false</SelfContained>
<CopyLocalLockFileAssemblies>true</CopyLocalLockFileAssemblies>
<PublishDir>$(MSBuildThisFileDirectory)..\..\artifacts\plugins\$(MSBuildProjectName)\</PublishDir>
<PathMap>$(MSBuildProjectDirectory)=$(MSBuildProjectName)</PathMap>
```

Publish must yield `<Plugin>.dll` + `.deps.json` + `.runtimeconfig.json`, plus upstream third-party
DLLs copied from the upstream Release build **except** `AssettoServer.dll`,
`AssettoServer.Shared.dll` and the plugin itself. Run the publish inside a pinned SDK container for
reproducibility (scripts detect `INSIDE_PLUGIN_PUBLISH_CONTAINER=1` and skip the docker dispatch).
Full pipeline, scripts and rite order: `references/publish-pipeline.md`.

## Testing — three projects, three purposes

1. **Unit tests** — do NOT reference the host at all. `<Compile Include="..\..\src\...">`-link only
   the service/model sources under test; fake the edges (`StubHttpMessageHandler` returning canned
   JSON, `FakeTimeProvider` with `Advance()`). `InternalsVisibleTo` exposes the internal ctors.
   Cover the adversarial paths: disabled flags, cooldown window, invalid JSON → "invalid data",
   backend 404 → "not found", timeout/HTTP failure → "unavailable".
2. **Command-runtime tests** — reference the real upstream, build a real
   `Qmmands.CommandService`, `AddModules(assembly)`, `ExecuteAsync("dzping", context)` against a
   `FakeCommandContext : BaseCommandContext(null!)` capturing `Replies`/`Broadcasts`. This proves
   commands survive Qmmands' reflection-based instantiation. Skipped when
   `ASSETTOSERVER_SOURCE_DIR` is unset.
3. **Bug-hunter tests** — Mono.Cecil static inspection of the **published DLL**
   (`PUBLISHED_PLUGIN_DIR` env), asserting the forbidden constructs are absent and the publish
   artifacts exist:

```csharp
var methodCalls = assembly.MainModule.GetMemberReferences()
    .Where(m => m.DeclaringType.FullName == "Qmmands.CommandContext")
    .Select(m => m.FullName);
Assert.DoesNotContain("System.IServiceProvider Qmmands.CommandContext::get_Services()", methodCalls);
```

On pass, the bug-hunter script writes `plugin-rite-status.json` (status, UTC timestamp, git short
commit) next to the DLL — the deploy side refuses to sync a DLL without a rite proof newer than it
(see `assettoserver-ops`). Test naming: `Method_describes_behavior_in_snake_case`.

## See also

- `code-locale` — plugin config keys, YAML file names and chat-command names are English even when the repo's prose is not; a domain term with no faithful translation is kept only when the item's glossary lists it.
- `assettoserver-csp-lua` — the client side of the scripts and packets this plugin serves: render
  doctrine, DirectWrite traps, packet layout mirroring, remote assets/audio by URL.
- `assettoserver-ops` — operating the server that loads this plugin; the deploy/sync gate that
  consumes `plugin-rite-status.json`.
- `bug-hunter` — the adversarial rite; its .NET track, the file
  `skills/bug-hunter/references/track-dotnet-plugin.md` in the `bug-hunter` skill, is the generalized
  version of the Mono.Cecil published-artifact inspection.
- `backend-resilience` — the fallback doctrine the backend-call section adapts to this runtime.
- `conventional-commit` — commit format used by this repo.
