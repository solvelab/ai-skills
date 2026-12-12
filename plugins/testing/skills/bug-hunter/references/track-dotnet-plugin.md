# Track — .NET plugin loaded by a host runtime

For plugins loaded into a host process you don't control (AssettoServer, game servers, extensible
daemons via `AssemblyLoadContext`). The failure class is unique: code that compiles and passes unit
tests, then crashes only inside the real host — so the hunt targets the **published artifact** and
the **host's instantiation path**, not just your logic.

## Scenarios

- **Forbidden-construct inspection (Mono.Cecil on the PUBLISHED DLL)**: maintain the list of
  constructs the host runtime cannot handle, or that the project bans, and assert their absence by reading the shipped
  assembly, not the sources:

  ```csharp
  using var assembly = AssemblyDefinition.ReadAssembly(publishedDllPath);
  var calls = assembly.MainModule.GetMemberReferences()
      .Where(m => m.DeclaringType.FullName == "Qmmands.CommandContext")
      .Select(m => m.FullName);
  Assert.DoesNotContain("System.IServiceProvider Qmmands.CommandContext::get_Services()", calls);
  ```

  Keep the two kinds apart, because only one is a fact about the host. **House rules** of a
  production AssettoServer plugin, which reported a crash without a recorded cause:
  `CommandContext.get_Services()` and command-module constructors with parameters. The host supports
  both — `Qmmands 5.0.2` fills constructor parameters from the context's provider
  (`assettoserver-plugin`) — so assert them only in a project that keeps the rule. **Host limit**,
  and **only for a host on `net8.0`** (`AssettoServer v0.0.54`): `System.Threading.Lock` type
  references, checked via `GetTypeReferences()`. An assert whose
  reason is "the type is missing in the host runtime" carries the TFM it holds for and reads the
  detected TFM before firing: on `v0.0.55-pre25` (`net9.0`) the type exists and a plugin using it
  loaded (`assettoserver-plugin`, block and forbidden-constructs table, 2026-09-05). Every new
  runtime crash earns a new Cecil assert; every version-scoped assert names its range.
- **Publish-shape check**: the artifact triple exists next to the DLL (`.deps.json`,
  `.runtimeconfig.json`); no host assemblies were copied into the plugin output.
- **Host-instantiation test**: drive the plugin through the host's real reflection path (e.g. a
  real `Qmmands.CommandService` + `AddModules(assembly)` + `ExecuteAsync(...)` against a fake
  context) — proving constructors, attributes and reply plumbing survive the host's path. Give the
  context the same provider the host passes: with a null one, every injected command fails.
- **Version-contract check**: the plugin was compiled against the upstream source tag matching the
  runtime release that will load it (build fails hard when the checkout is missing/wrong).

## Generating and scoring here: the scoring question is already answered

**Score — by the Cecil assert set, not by mutating the source.** Mutation testing scores a suite over
logic: it breaks the code and asks whether the tests noticed. The failure class this track exists for
is a different one — code that compiles, passes its unit tests, and then dies inside the host — and a
mutation score over the sources says nothing about whether the **published assembly** survives the
host's reflection path. The scoring instrument for that class is already prescribed above: the
Mono.Cecil asserts read from the shipped DLL, plus the `plugin-rite-status.json` proof the deploy
gate refuses to skip. What that instrument does **not** cover is the plugin's own logic, where a
suite can still be thin; nothing here measures that today.

`Stryker.NET` is the tool a reader will reach for to close that half. **This catalog has not run it**
— no .NET SDK was present when this track was written (`command -v dotnet` -> absent, 2026-09-07) —
so it is a pointer, not a prescription, and no command for it is given here. If you run it, scope it
to the project the change touched, the way the Python track scopes its session, and add what you
measured to this file.

**Generate — unprobed.** Property-based generation applies to the pure parts of a plugin, the parser
and the clamp, the same as anywhere else. No generator was probed on this stack, so none is named:
the condition in the stack-agnostic SKILL.md still holds, and the tooling is left to the reader.

## Rite proof

On a green run, write a machine-readable proof next to the artifact —
`plugin-rite-status.json` with `status`, `checked_at_utc`, `git_commit` — and make the deploy-side
sync script refuse any DLL whose proof is missing **or older than the DLL**. The gate turns "did
you run the bug-hunter?" from a question into a file check.

## Exit criteria

Every known runtime incompatibility has a Cecil assert against the published assembly; the
host-instantiation test passes; the rite proof is written; the deploy gate consumes it. A new
"works in tests, dies in the host" incident is closed only when its construct joins the forbidden
list.
