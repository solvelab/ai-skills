---
name: fivem-fallback
description: >-
  FiveM/Lua adaptation of the backend-resilience doctrine: safe defaults, SafeCall/clampNum helpers,
  boot-time config retry, negative cache and NUI error signaling for FiveM resources calling an external
  backend, config store (Consul/KV), or another resource. Use when a FiveM resource makes HTTP/export
  calls that can time out, return 5xx, return partial payloads, or hit a dependency that is down — or
  when adding config fetch, NUI callbacks that call the backend, or retry logic in Lua. For non-FiveM
  services use backend-resilience instead.
metadata:
  author: solvelab
  version: 1.5.1
  category: fivem
license: MIT
compatibility: Works in any environment with filesystem access.
---

# FiveM fallback & resilience (Lua adaptation)

> **Verified against**: `Lua 5.4.8` · `citizenfx/fivem` at commit `6fd665a3` (2026-09-02) ·
> `citizenfx/natives` at `7263f211` (2026-08-17). Probed on 2026-12-14 on a test FXServer,
> `FXServer-master v1.0.0.35245 linux`: the blocks of this skill, extracted verbatim (only export and
> event names prefixed), ran on the real runtime — `SetTimeout`, net-event handlers, a cross-resource
> export, `promise`/`Await` and `PerformHttpRequest` against an HTTP service served by a resource.
> Substituted, because they need a game client: `RegisterNUICallback`, `TriggerServerEvent` and
> `TriggerClientEvent` (looped through local events). Observed: ok 1 answer after 1 request; 503,503,200
> 1 answer after 3; 422 1 answer after 1; 500 1 answer after 10 attempts; refused connection 1 answer
> after 10 attempts at status `0`. A service that accepts and never answers still returned no
> callback after 200 s (the 5 s timeout is checked only on an active connection), and the `SetTimeout` deadline
> in the client ended it at status `0` in about 5 s. Not probed: the client half inside a game client
> (the NUI callback registration and the two event triggers), and the backend behaviour was observed
> on the DriveZone servers and carries no artifact number here. That server run was of the **previous**
> HTTP client, with up to 10 attempts. The current one, which sends a write once and has the jittered wait
> and the total deadline, was run on 2026-12-22 with stubbed runtime functions and a virtual clock on
> `Lua 5.4.9`: POST answered 500 or never answered, 1 request; GET answered 500, 3
> requests; GET never answered, 2 requests and the failure returned at 8 s. The same day it ran unchanged on
> the FXServer build above, with the same counts and times, and `json.decode` returned `nil`, without raising,
> for HTML, plain text, an empty string, truncated JSON and `nil`. The `buy` example, whose error
> value also changed since, ran the same way: 1 answer in 6 of 6 cases. Probed on 2026-12-12: all 6 fenced Lua
> blocks load on Lua 5.4. Probed on 2026-09-05: `PerformHttpRequest`, `GetConvar`, `GetGameTimer`,
> `CreateThread`, `Wait` and `RegisterNUICallback` resolve in `ext/native-decls/`,
> `data/shared/citizen/scripting/lua/scheduler.lua` or `natives/MISC/`.

**Doctrine lives in `backend-resilience`** — read it first: safe defaults, one shared helper,
response-shape validation, clamping, bounded retries, negative cache (never negative-cache a real 404),
in-flight dedupe. This skill is the FiveM/Lua mechanics only.

## SafeCall / clampNum (Lua)

```lua
-- Returns (ok, value). On any failure returns (false, fallback) — never throws.
local function SafeCall(fn, fallback)
  local ok, res = pcall(fn)
  if not ok then return false, fallback end
  return true, res
end

local function clampNum(v, lo, hi, default)
  v = tonumber(v)
  if not v then return default end
  if v < lo then return lo elseif v > hi then return hi end
  return v
end
```

## Config via exports with hardcoded fallback

```lua
local FB = { xpPerLevel = 100, maxLevel = 50 }     -- hardcoded safe default
local ok, cfg = SafeCall(function() return exports["rest-api"]:ConfigJob() end, nil)
if not ok or type(cfg) ~= "table" or type(cfg.data) ~= "table" then
  cfg = { data = FB }                               -- degrade, don't crash
end
local maxLevel = clampNum(cfg.data.maxLevel, 1, 999, FB.maxLevel)
```

Validate the shape (`type(cfg) == "table"`, expected field present, expected status/code) before
trusting `data` — transport success is not payload validity.

## Boot-time config: retry then degrade (CreateThread)

```lua
CreateThread(function()
  local deadline = GetGameTimer() + 60000            -- bound the WALL CLOCK, not just the count
  local wait = 500
  while GetGameTimer() < deadline do
    local ok = SafeCall(refreshConfig, false)
    if ok then return end
    Wait(math.random(wait, wait * 2))                -- jittered, growing backoff
    wait = math.min(wait * 2, 8000)
  end
  -- still down → run on hardcoded fallback; log it; let a later event refresh
end)
```

The deadline is the point: a fixed `for 1, 20 do ... Wait(3000)` loop wrapped around a client that
itself retries multiplies out to minutes of boot with no upper bound anyone wrote down.

## NUI callbacks must signal failure

A NUI callback that triggers a backend call must tell the UI when it fails — otherwise the panel shows
stale state with no error. Don't leave the callback hanging; send an explicit error back.

`RegisterNUICallback` exists only on the client, while `PerformHttpRequest` and the bridge's server
exports exist only on the server, and a client callback has no player `source`. The call crosses a
net event in both directions:

```lua
-- client
local pending, nextId = {}, 0

local function finish(id, result)
  local cb = pending[id]
  if not cb then return end                          -- already answered or timed out
  pending[id] = nil
  cb(result)
end

RegisterNUICallback("buy", function(data, cb)
  nextId = nextId + 1
  local id = nextId
  pending[id] = cb
  TriggerServerEvent("shop:buy", id, data)
  SetTimeout(10000, function()                       -- no answer: the UI must not freeze
    finish(id, { ok = false, error = "unknown" })
  end)
end)

RegisterNetEvent("shop:buy:result", finish)
```

```lua
-- server
RegisterNetEvent("shop:buy", function(id, data)
  local src = source                                 -- capture before the backend call yields
  -- validate `data` here: it comes from the client (see fivem-lua)
  local ok, res = SafeCall(function() return exports["rest-api"]:Buy(src, data) end, nil)
  if not ok or type(res) ~= "table" or res.code ~= "OK" then
    -- a refusal carries the backend's code; no code = the buy may have landed
    local reason = type(res) == "table" and res.code or "unknown"
    TriggerClientEvent("shop:buy:result", src, id, { ok = false, error = reason })
    return
  end
  TriggerClientEvent("shop:buy:result", src, id, { ok = true, data = res.data })
end)
```

On `"unknown"` the UI re-reads the state (balance, inventory) before it offers the purchase again. A plain
"try again" button is a retry of a write made by hand.

## Shared HTTP client (retry only on 5xx or no response)

All Lua→backend traffic goes through ONE shared wrapper: at most 3 attempts, **only on 5xx or status
`0`** (how FXServer reports a refused connection or a DNS failure) — a 4xx is an
answer, not a transport failure (same doctrine as the 404 negative-cache exception) — service-token
header injected without overwriting the caller's, a 5 s deadline per attempt (`SetTimeout`: the runtime's own
timeout does not fire on a connection that accepts and never answers), and a loud-fail placeholder hostname so misconfig
breaks visibly instead of silently hitting localhost. Production-extracted implementation:
`references/http-client-retry.md`.

Bound it the way `backend-resilience` requires, because an attempt count alone does not:

- **Give the call a deadline**, not just a retry count. 10 attempts at a 5s timeout is a 50s worst
  case, and any loop around the client multiplies it. Keep the total under
  what the caller (a player action, a NUI callback) can actually wait for — 3 attempts is the right
  order of magnitude on a player-facing path.
- **Jitter the wait** (`Wait(base * 2^n * math.random())`). A fixed ramp puts every FiveM instance on
  the same retry instant and re-kills the backend as it recovers.
- **Retry only what is safe to repeat.** A 5xx on a GET is a blip; a 5xx on "buy this item" is
  ambiguous — the write may already have landed. Retry it only when the backend honors an idempotency
  key you send on every attempt; otherwise surface the failure to the player. The wrapper counts `PUT` and
  `DELETE` as writes too. That is stricter than `backend-resilience` on purpose: they are safe to repeat
  only if the backend implements them that way, and the wrapper cannot know.

## Concurrency

Guard against duplicate in-flight requests for the same key (a one-shot flag / dedupe) so concurrent
triggers don't spawn N identical backend calls and overwrite each other out of order — the Lua
equivalent of single-flight.

## See also

- `backend-resilience` — the stack-agnostic doctrine this skill adapts.
- `fivem-lua` — general CitizenFX conventions.
- `bug-hunter` — the Lua track validates fallback under "backend down / partial payload / race".
