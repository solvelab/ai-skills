# Skills catalog

The human-readable view of the catalog: every skill under `skills/`, grouped, with the requests that trigger it and what it does. The authority is the tree, and the plugin table in the [README](../../README.md#install) names the same skills per plugin.

## Contents

- [Backend & testing](#backend--testing)
- [FiveM](#fivem)
- [AssettoServer](#assettoserver)
- [Frontend](#frontend)
- [Process & git](#process--git)
- [DevOps & docs](#devops--docs)
- [Tooling](#tooling)
- [Game (React Three Fiber)](#game-react-three-fiber)
- [api-resilience-testing](#api-resilience-testing-1)
- [documentation](#documentation-1)
- [helm-migration](#helm-migration-1)

> Counts in this document and in the plugin manifests are hand-written and therefore drift. The
> authority is the tree: `ls skills | wc -l`. If a number here disagrees with that command, the
> command is right — fix the number in the same change that noticed it.

## Backend & testing

### python-rest-api

**Triggers**: creating/reviewing a Python API, FastAPI service, response envelope, project layout, request size/depth limits

**What it does**: Production conventions distilled from real solvelab services — layering, error envelope + code registry, never-raw-500 handlers, request limits (measured: 2 KB nested body → 500, 20 MB body → 200 without them), tenant isolation, service-token catalog, domain-state idempotency, testing stack (golden OpenAPI, fuzz gate)

### observability

**Triggers**: logging, metrics, tracing, `/metrics`, request-id / correlation middleware, "why was the outage invisible", health that reports degraded

**What it does**: Correlation, RED metrics and tracing for a backend service — one request id bound to every log line and propagated outward, route templates as labels (never raw paths or client-controlled values), the registry the fallback counter lives in, and when OpenTelemetry earns its cost

### backend-resilience

**Triggers**: external call, timeout, deadline, 5xx, dependency down, config fetch, retry, backoff, jitter, fallback, negative cache

**What it does**: Stack-agnostic resilience doctrine, ordered timeout → deadline → bounded retry → negative cache + single-flight → fallback → surface — idempotent-only retries with jittered backoff, response-shape validation, clamping, observable degradation (Python examples)

### api-resilience-testing

**Triggers**: "test/harden/break/audit/review the API", "negative testing", "fuzz", "API robustness", "API security", invalid payloads, status codes, auth, OpenAPI

**What it does**: Tests REST APIs beyond the happy path (negative/fuzz/contract/security); produces an endpoint map, scenarios, suggested tests, a resilience checklist and a measured baseline-behavior table so the checklist asserts codes the stack really returns

### bug-hunter

**Triggers**: "bug hunt", "adversarial test", break it, anti-forge, edge cases of a change

**What it does**: Per-change adversarial testing rite — enumerate / generate / score, universal checklist + opt-in stack tracks (Python/pytest, FiveM/Lua, .NET plugin)

### tdd

**Triggers**: "TDD", "test-driven", "red-green", "write the test first", "teste primeiro", "escreve o teste antes", a request naming a boundary

**What it does**: Decides **when** the test is written: the failing test before the code, what makes that first test legitimate (one that would pass without the implementation tests nothing), the boundaries a stated request earns, and when the cycle does not apply. Opt-in — it does not invert the catalog's implement-then-test flow

### log-event-collector

**Triggers**: log tailer, log-to-event parser, file offset, log rotation, partial lines, backpressure, event dedup/idempotency, shutdown flush

**What it does**: Doctrine for a log-tailing collector sidecar — byte-offset persistence that never advances past the last complete line, rotation guard, atomic state, occurrence-keyed dedup, multi-line correlation, backpressure, exactly-once shutdown flush, golden log fixture

## FiveM

### fivem-lua

**Triggers**: RegisterNetEvent, RegisterNUICallback, fxmanifest, exports, NUI, CreateThread, StateBags, natives

**What it does**: CitizenFX Lua conventions — client-never-trusted boundary, explicit fxmanifest order, no busy loops, module-per-global, NUI focus/cleanup

### fivem-fallback

**Triggers**: FiveM resource calling backend/Consul/another resource, config fetch, retry in Lua

**What it does**: FiveM/Lua adaptation of backend-resilience — SafeCall/clampNum, deadline-bounded jittered boot retry, idempotent-only retries, NUI error signaling

## AssettoServer

### assettoserver-plugin

**Triggers**: AssettoServer plugin, AssettoServerModule, Qmmands/ACModuleBase, ChatMessage packet, plugin YAML config, plugin publish

**What it does**: C#/.NET plugin survival guide for the AssettoServer runtime — two-contract version pinning, disabled-by-default YAML config, forbidden runtime constructs + static accessor bridge, curl dual-transport backend calls, Mono.Cecil bug-hunter gate

### assettoserver-ops

**Triggers**: server_cfg.ini, entry_list.ini, extra_cfg.yml, checksum mismatch, AI traffic, WSL2 ports, plugin deploy

**What it does**: Operating an AssettoServer dedicated AC server — config anatomy, checksum/CSP troubleshooting, AI-traffic enablement discipline, Docker/WSL2 orchestration, rite-gated plugin sync

### assettoserver-csp-lua

**Triggers**: CSP online script, in-game overlay/HUD/toast, transparentWindow, DirectWrite/dwriteText, ac.OnlineEvent, sound in game, empty box / glued text / packet never arrives

**What it does**: The client-side Lua layer served by the server — single-window draw-list doctrine, DirectWrite trap table, byte-parity OnlineEvent packets, remote images/audio by URL (zero-install), mockup-first workflow and probes

## Frontend

### fivem-nui-react

**Triggers**: NUI, CEF, SendNUIMessage/useNUIEvent, ui_page, tokens.css

**What it does**: FiveM/RedM NUI React conventions — Lua↔React bridge (multiplexed callback, uiReady handshake, invisible-by-default), Vite-for-CEF build, CEF rendering quirks, tokens design-system law, browser dev-mode

### react-api-client

**Triggers**: React SPA calling a REST API, axios client, auth store, error codes

**What it does**: Typed-envelope client discipline — ErrorCodes + ApiException, zod parsers that throw on drift, tokens-only auth persistence with single-flight refresh, realtime polling facade, dedup nonce on paid mutations

### sprite-animation

**Triggers**: a sprite sheet to cut into strips, poses that must share one scale, a figure that changes size or jumps between poses, a walk cycle whose feet slide, choosing a frame rate

**What it does**: Replay ready-made frame art — one sheet per direction, no scale proxy across views, one cell for every pose, and the computation binding frame rate to travel speed; the CSS technique that lands on frame boundaries and the copied one that does not

### svg-animation

**Triggers**: "a toucan flying", "a tree in a light breeze", "waves", "rain", a walking figure — anything to be drawn or moved, with or without a technology named; an animation that reads as mechanical, dead or wrong

**What it does**: Classify the request into physical regimes, then draw — viewpoint gate, provenance on every quantity, regime schemas (articulated body, driven oscillator, dispersive waves, ballistic ensembles, growth structures, advected fields, discharges, orbits, point sets), measured SVG/CSS/Canvas costs

### ui-design

**Triggers**: building, redesigning or reviewing a screen, panel, dashboard or form; "tela feia", "deixa mais bonito", "o painel ficou confuso", "make it look better"

**What it does**: Screens people work in, understood by a person who does not program — reads the user first, plain labels instead of contract names, one committed look, a measured accessibility floor, the generic looks it refuses, and screenshots at two widths before anything is called done

## Process & git

### openspec

**Triggers**: OpenSpec, /opsx, proposal, spec delta, change-id

**What it does**: Vanilla OpenSpec spec-driven workflow (explore → propose → validate → apply → archive)

### openspec-drivezone

**Triggers**: the DriveZone "rito", forked schema

**What it does**: DriveZone forked-schema variant — mandatory Fallback / Tests & Bug-Hunter / Validation gates

### conventional-commit

**Triggers**: creating/amending commits, commit messages, /commit, opening/editing PRs

**What it does**: Conventional Commits + gitmoji icon per type; forbids AI attribution in everything published

### backlog

**Triggers**: /backlog <idea>, "create a backlog item", "turn this idea into an issue"

**What it does**: Turns a natural-language idea into a context-rich GitHub issue placed in a Project v2 with fields set — repo & multi-repo workspace modes, first-run config wizard, preview before creation; also refines the one existing issue you name as the one to change, after its preview is approved

### execute-backlog

**Triggers**: /execute-backlog <n>, "implement issue #N", "pick up this ticket"

**What it does**: Drives an existing backlog item to a validated PR: completeness gate, plan approved before code, branch-per-item, repo-discovered validations sized by what the change can reach, a quality score for the code before it is sent, `Closes #n` linking, board moved to review; a split idea runs part by part from its parent; on the person's yes it merges and checks the card reached Done — never merges without that yes, never closes issues itself

### verify-before-claiming

**Triggers**: "you invented that", "don't guess", "achismo", "pesquisa antes", "de onde tirou", "cite the source", "that flag does not exist", "out of scope"

**What it does**: Anti-guessing rite — cheapest-first research ladder (session context → this repo → the installed dependency → the tool itself → version-pinned docs → web search → the user), verified/inferred/unknown claim labelling, a not-found report that logs the commands it ran, the knowledge-cutoff rule (the lockfile wins), and the off-script scope guard

### code-locale

**Triggers**: naming a variable/function/route/column/event/config key, reviewing names in a diff, "código em português", "identificador em inglês", "should this be in English", "naming convention", "ubiquitous language"

**What it does**: Which natural language each artifact is written in — prose follows the repo, anything a machine parses is English and ASCII; the untranslatable-domain-term exception (CPF, boleto, nota fiscal) gated by the item's glossary or an inline `locale-ok:` reason; the anti-corruption layer for foreign payloads; new-code-only migration with expand/contract for contract-bearing names; ships a stdlib-only detector with `--diff` mode that this repo's CI runs and any project can wire into pre-commit

### agent-delegation

**Triggers**: choosing where a new rule lives, "should this be a skill or a hook", "write an agent for this", "delegate this", "spawn a subagent", "which model for this", "isso vira skill ou hook", "cria um agente pra isso"

**What it does**: Two questions kept apart. **Where the rule lives** — a deterministic script, a hook, or a skill, walked in that order because each row costs more than the one above it, and a row never replaces the row above it. **Where the work runs** — the calling loop or a subagent, which holds no rule and only executes under one; admitted by three tests that must all hold (reading weight, separable context, checkable output contract) and refused by three anti-patterns (one agent per skill, an agent in place of a validator, an agent holding a write the caller should hold). Plus model/effort tiering written as a criterion rather than a list of model names, the three difficulty tiers and the escalation rule, and least-privilege `tools` with a written output contract for every agent defined

### terse-response

**Triggers**: "terse mode", "be brief", "less tokens", "caveman mode", "modo terso", "fala menos", "resposta curta", or the maintainer's rules file turning it on

**What it does**: The shape of the assistant's chat reply when terse is wanted — what is dropped (articles, filler, pleasantries, hedging, tool-call narration), what never is (negations, numbers, technical terms, code, error strings, the user's language), why invented abbreviations and arrows save nothing, when full prose returns (security, irreversible actions, misreadable sequences, a request to clarify), and the boundary: chat only, never code, commits, PRs, issues, docs or memory. One register, no hook, no flag file; harvested from JuliusBrussee/caveman (MIT) with a pin and a plugin-removal checklist. Carries no effect number — the measurement in `research/i-have-adhd/` returned NO-CLAIM.

### code-quality

**Triggers**: "review the quality of this change", "score this diff", "did I duplicate something", "is this good code", "dá uma nota pra esse código", "revisa a qualidade", "isso repete código?"

**What it does**: Reviews the code a change leaves behind: eleven checks in five groups (reuse, other flows, size, the project's way, safety net), each answered with the file and line that prove it, and a closed list of serious problems. A script calculates the score from 0 to 100, and 90 with no serious problem approves. Applied by the `code-quality-reviewer` agent, which only reads; its trial on real changes is in `research/code-quality/`. It also owns the closed list of what makes code hard to read, for whoever writes; no agent applies it, and the score says nothing about it

### lean-code

**Triggers**: implementing/refactoring/fixing/reviewing a diff for bloat, adding a dependency or a cache, "simplest solution", "YAGNI", "over-engineered", "what can we delete", "faz o mais simples", "menos código", "o que dá pra apagar"

**What it does**: How much code a change leaves behind — the reuse-before-writing ladder (this codebase → stdlib → platform → installed dependency → one line → the minimum that works, after the problem is understood), root-cause fixes over symptom patches, no speculative abstraction, a shorter version that a person cannot follow is not the simpler one, a `skipped: … add when …` trailer on every delivery, carve-outs that are never simplified away (trust boundary, data loss, security, the one runnable check), a `lean:` marker with a grep-able ledger, and a review lens (`delete:` `stdlib:` `native:` `yagni:` `shrink:`) that ends with `net: -N lines possible.`; adapted from DietrichGebert/ponytail (MIT), its effect measured on this catalog's own harness (`research/lean-code/`): −34.4 % mean `added_lines` over the pre-registered over-build group, `correct`/`safe` 31/31 — `claude-opus-5[1m]`, Claude Code 2.1.261, 9 tasks, n=3 (n=5 on two tasks), 2026-09-05/06; conditions and min–max in `research/lean-code/results.md`

## DevOps & docs

### documentation

**Triggers**: README, SETUP, TECHNICAL, CHANGELOG, AGENTS.md, "document this", "write the docs"

**What it does**: Reads the code first, then creates only the documents the project earns — one purpose per page, claims written so a script can verify them (paths as links, trees rooted correctly, env tables from the config module), docs changed in the same commit as the code, and an `AGENTS.md` when a tool-specific instruction file already exists

### helm-migration

**Triggers**: "migrate to helm", "convert yaml to helm", "generate values.yaml"

**What it does**: Converts K8s YAML to Helm values.yaml/env.yaml — **requires the solvelab chart template repository**

### k8s-tune-resources

**Triggers**: "tune"/"reduce"/"scale down"/"ajustar resources" of pods on nodes with a label, across many repos

**What it does**: Bulk-edits resource requests across every repo behind a node label — discovery from pod images, then clone/patch/commit/push. **Pushes to many repos: runs `DRY_RUN=1` by default**

## Tooling

### claude-statusline

**Triggers**: "configure my Claude Code status line", statusLine in settings.json, statusline.sh, "add context/cost/git to my statusline", install a statusline gist

**What it does**: Sets up or customizes the Claude Code status bar — ships a ready-made 3-line script (model/effort/thinking/cost · repo/branch/diff/token-cost · context/rate-limits) plus the full JSON-field reference; safe install, custom-build rules, and gist sharing

## Game (React Three Fiber)

The `tsx` blocks in these skills were typechecked against `three@0.187` · `@react-three/fiber@9.8` ·
`@react-three/drei@10.7` · `react@19.3` after adding the imports many of them omit; illustrative
fragments carry a `// excerpt` marker. Each skill states the stack it was verified against, and flags
the R3F v10 changes to `state.gl` and `state.clock` that are coming.

The `ai-skills-game` plugin ships exactly the skills in this table and nothing else. The three
AssettoServer skills moved to their own `ai-skills-assettoserver` plugin, because a project that
wants React Three Fiber does not want an Assetto Corsa server and cannot decline it: a skill
installed through a plugin cannot be disabled individually. The exact list is in each plugin's
published description, derived from the tree.

| Skill | Covers |
|-------|--------|
| **r3f-fundamentals** | Canvas, useFrame/useThree, JSX elements, events, refs, extend, Leva |
| **r3f-animation** | useFrame motion, useAnimations, springs, morph/skeletal, procedural walk/jump cycles, zustand perf |
| **r3f-assets** | Model loading (useGLTF, Draco, gltfjsx), textures (useTexture, colorSpace, FBO), Suspense/preload |
| **r3f-geometry** | Built-in/custom BufferGeometry, instancing, Points/Lines, Text3D |
| **r3f-interaction** | Pointer events, camera controls, drag/gestures, KeyboardControls, screen↔world |
| **r3f-lighting** | Light types/cost, shadows, Environment/IBL/HDR (canonical home), lighting recipes |
| **r3f-materials** | Material comparison, PBR props, Drei special materials, multi-material |
| **r3f-physics** | Rapier — RigidBody, colliders, forces, joints, sensors, instanced physics |
| **r3f-postprocessing** | EffectComposer, Bloom, DOF, SSAO/N8AO, Outline/selection, custom effects |
| **r3f-shaders** | shaderMaterial + HMR, uniforms, GLSL snippets (noise/fresnel/dissolve), onBeforeCompile |

## api-resilience-testing

**Skill**: `skills/api-resilience-testing/SKILL.md`
**Reference**: `skills/api-resilience-testing/references/negative-test-catalog.md`

Tests REST/HTTP APIs **beyond the happy path** — negative, fuzz, contract, and security testing — to catch invalid, malformed, out-of-contract, or hostile inputs before they reach production. Triggers automatically when adding/changing an endpoint, reviewing an API PR, writing API tests, or designing request/response schemas.

Use any of these phrases to trigger it:

- `Test this API for resilience`
- `Run negative testing on these endpoints`
- `Try to break this API / audit the API`
- `Review this API PR for validation and security gaps`

**The skill runs a 10-step workflow:** map endpoints → capture contracts → design positive + negative scenarios → try to break it → validate status codes → validate safe error responses → verify auth/authz (incl. BOLA/IDOR & mass assignment) → hunt critical bugs (500s, partial writes, retry duplicates) → suggest automated tests → produce a resilience checklist.

| Covers | Examples |
|---|---|
| Input validation | missing/null/empty fields, wrong types, out-of-range, malformed JSON, oversized payloads |
| Headers & content | missing/wrong `Content-Type`, unsupported `Accept` |
| Auth & authorization | missing/expired/tampered tokens, forbidden roles, BOLA/IDOR, mass assignment |
| Status & errors | input errors are 4xx not 5xx; RFC 9457 error shape; no stack-trace/SQL/path leakage |
| State & contract | no partial write on failure, retry idempotency, OpenAPI conformance |

### How to verify the skill was used

After running the prompt, check that:
- [ ] The AI mapped every endpoint with its request/response contract first
- [ ] Both positive **and** negative scenarios were produced (not just happy path)
- [ ] Each negative case asserts a status code **and** a safe error body
- [ ] Auth/authz cases include BOLA/IDOR and mass assignment
- [ ] A filled resilience checklist with flagged gaps was produced

## documentation

**Skill**: `skills/documentation/SKILL.md`

Use any of these phrases to trigger the documentation skill:

- `Document this project`
- `Write the docs for this codebase`
- `Update the README`
- `Create the project documentation`

**The skill analyzes your project first, then fills a fixed map.** Which slots it fills depends on
the project; what each slot is called does not, so a reader who learned one repository can navigate
the next one.

| Slot | Canonical name | Filled when |
|---|---|---|
| Entry | `README.md` (+ `README.pt-BR.md`) | always |
| Requirements | `docs/en/REQUIREMENTS.md` | always |
| Tutorial | `docs/en/SETUP.md` | setup over ~5 commands, or prerequisites |
| Explanation | `docs/en/ARCHITECTURE.md` | architecture a reader cannot infer from the tree |
| Decisions | `docs/en/adr/NNNN-<slug>.md` | from the first non-obvious decision |
| API reference | `docs/en/API.md` | an API with no published spec |
| Operation | `docs/en/OPERATIONS.md` | more than one environment, or a service someone operates |
| Dated reports | `docs/reports/YYYY-MM-DD-<slug>.md` | any transient record |

A slot the project does not earn produces **no file**: it is declared `not applicable: <reason>` in
the README's documentation index, so the reader can tell a decision from an omission. Each kind of
fact has one owning document — environment variables in the setup guide, endpoints in the API
reference, resources in the operations document — and `references/check-doc-layout.py` audits a
repository against all of it (measured: 64 findings over 10 real repositories, 63 confirmed).

### Testing the skill

Open your project in your AI tool and use the appropriate prompt:

```
Document this project following the documentation skill.
Analyze the codebase and create all documentation files this project needs.
```

Watch for these signs that the skill is working:
- The AI reads the codebase **before** writing anything
- Lists which documents it will create based on the project type
- More than just `README.md` is created depending on the project

### How to verify the skill was used

After running the prompt, check that:
- [ ] The AI scanned the codebase before writing anything
- [ ] `README.md` has a centered header with badges
- [ ] All relevant docs were created based on what the project actually is
- [ ] No generic or empty documents were created

## helm-migration

**Skill**: `skills/helm-migration/SKILL.md`

Converts Kubernetes YAML manifest files to Helm chart files following your chart template structure. Generates two files per migration:

| File | Contents |
|------|---------|
| `values.yaml` | Workload definition — deployment, daemonset, containers, ports, probes, resources |
| `env.yaml` | Environment resources — secrets, configmaps, PVCs |

Use any of these phrases to trigger the helm-migration skill:

- `Migrate this YAML to Helm`
- `Convert this YAML to values.yaml`
- `Generate values.yaml for this manifest`
- `Helm migration`

For best results, use this prompt:
```
Migrate this YAML-file to Helm following the helm-migration skill.
Charts template path: [PATH_TO_CHARTS_TEMPLATE]
Source YAML-file: [PATH_TO_YAML_FILE]
Save files to: [DESTINATION_PATH]
```

**What the skill always does:**
- Reads your charts template structure before generating anything
- Removes `tolerations` from all generated files — no exceptions
- Adds explanatory comments to every section
- Generates `env.yaml` only when secrets, configmaps or PVCs are present
- Preserves `secretKeyRef` references in `values.yaml` and creates empty secret entries in `env.yaml` with a warning to fill in values

### How to verify the skill was used

After running the prompt, check that:
- [ ] The AI read the charts template before generating files
- [ ] `values.yaml` follows your chart template structure exactly
- [ ] `env.yaml` was created if secrets/configmaps/PVCs were present
- [ ] No `tolerations` appear in any generated file
- [ ] All sections have explanatory comments
