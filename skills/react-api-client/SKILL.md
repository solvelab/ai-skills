---
name: react-api-client
description: >-
  Conventions for React SPAs consuming a typed-envelope REST API (the frontend counterpart of
  python-rest-api), distilled from a production platform frontend. Use when building or reviewing a
  React app that talks to a backend — API client with envelope discipline and typed error codes,
  zod domain parsers that throw on payload drift, auth store factory (tokens-only persistence,
  single-flight refresh, handler injection), realtime as a polling facade, and dedup nonces on paid
  mutations. Not for FiveM NUIs (CEF) — that is fivem-nui-react.
metadata:
  author: solvelab
  version: 1.2.1
  category: frontend
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---

# React SPA ↔ typed-envelope API

> **Verified against**: `typescript 7.0.2` · `axios 1.22.0` · `zustand 5.1.0` · `zod 4.6.7`. Probed on
> 2026-12-12: the six modules in `references/api-client.md` were extracted, compiled in strict mode and
> run on Node 26 against a FastAPI 0.168.0 service built from the reference of `python-rest-api`: 21 of 21
> checks, among them three concurrent 401s with one refresh, a POST body that survives the retry, a 422
> turned into per-field messages, an HTML error body and payload drift. Not exercised: a browser, the
> boot gate and the realtime facade, which are prose only.

The backend (`python-rest-api` skill) speaks `{status, code, message, data}`. These conventions
keep the frontend honest about it: the front only EXHIBITS state and SENDS intents — balance,
cost, cooldown, permission and availability are validated server-side, always.

## API client (axios wrapper)

- Thin typed verbs (`get/post/put/patch/delete<T>`) that return `res.data` — the client does NOT
  unwrap the envelope; domain parsers do (see below). Factory (`createApiClient`), never a
  singleton import: each app wires its own baseURL/handlers.
- **Handler injection breaks the api⇄auth import cycle**: `setAuthHandlers({ getAccessToken,
  onUnauthorized, refresh? })` — the client never imports the auth store.
- Error contract, enforced in ONE response interceptor:
  - **401** → single-flight `refresh()` (concurrent 401s share one in-flight promise) → retry the
    original request exactly once (`_retried` guard) → still failing ⇒ `onUnauthorized()` +
    `UNAUTHORIZED`. If the app has no refresh endpoint, omit `refresh` — a 401 logs out
    immediately (explicit, not accidental).
  - **403** → `NOT_PERMITTED`, and it NEVER logs the user out.
  - Everything else → `normalizeError` → typed `ApiException`.
- `skipAuth` per-request flag for login/refresh routes (no Authorization injection, no retry loop, and a
  failed login keeps the server's message instead of "session expired").

Implementation: `references/api-client.md`.

## Typed error taxonomy

- One `ErrorCodes` enum for every code the UI branches on (`INSUFFICIENT_BALANCE`,
  `COOLDOWN_ACTIVE`, `TARGET_OFFLINE`, `LIMIT_REACHED`, `NOT_PERMITTED`, `UNAUTHORIZED`,
  `VALIDATION_ERROR`, `NETWORK`, `CANCELED`, `UNKNOWN`, ...). `normalizeError` maps: aborted by the app →
  `CANCELED` (never shown to the user); no response → `NETWORK` (timeout vs offline message); known body
  `code` → itself; else status-derived; else `UNKNOWN`.
- **A 422 reaches the form as `err.fields`** (`{ email: 'Field required' }`), converted from the list of
  `{ field, message, type }` the backend sends in `details`.
- **Callers branch on `err.code` only** — never on HTTP status, never on message strings. Raw
  backend codes outside the enum stay readable on `err.raw.code` for feature-specific handling.
- **Error paths never reach a domain parser.** Every non-2xx goes through `normalizeError`, which is
  why an error body that is not the envelope at all still resolves to a code instead of throwing a
  drift error. That case is real, not hypothetical: a request rejected by the reverse proxy for size
  (`413`) or by a gateway never reaches the application's exception handlers, so its body is HTML or
  empty. Handing it to a zod parser would report "payload drift" for what is actually a working
  guard — see `python-rest-api` ("Request limits").

## Domain parsers: throw on drift

Every **successful** response body goes through a zod schema per domain that validates the envelope AND
transforms snake_case → camelCase. A missing/wrong-typed field **throws** — a forged or partial
payload is a failure, never a half-built cache entry. The parser is the only place that knows the
wire shape.

## Auth store (factory, not singleton)

- `createAuthStore({ persistKey })` — zustand vanilla store per app.
- **Persist ONLY tokens** (`partialize`); `user`/`isAuthenticated` are re-derived at boot via
  `GET /auth/me` — never trusted from storage.
- Probe localStorage with a real write and degrade to an in-memory Map (private-mode safe).
- Boot gate: token-but-no-user → fetch `/me` → `setSession`, else `clear()`; guard StrictMode
  double-mount with a `cancelled` flag.

## Realtime = facade over polling

- Define a `RealtimeAdapter` interface consumed via one hook (`useRealtimeChannel`); ship a
  `PollingAdapter` with per-domain cadence (wallet 10s, presence 15s, ranking 30s...), ref-counted
  subscriptions, and `apply()` distinguishing **delta** (`setQueryData`) from **signal**
  (`invalidateQueries`). SSE/WS arrive later as adapters — zero consumer churn.

## Paid mutations: dedup nonce

Every mutation that charges money carries a client-generated `dedup_key`
(`crypto.randomUUID()` with a time+random fallback for non-secure contexts — LAN/IP access has no
`crypto.randomUUID`). The backend makes the retry a no-op; the double-click double-charge class of
bug dies at the contract level.

## See also

- `code-locale` — the domain model past the zod parser is English — that parser boundary is the anti-corruption layer even when the repo's prose is not; a domain term with no faithful translation is kept only when the item's glossary lists it.
- `ui-design` — what the screen shows for the loading, empty and error states this client reports.
- `python-rest-api` — the backend envelope/code registry these conventions consume.
- `fivem-nui-react` — React inside the game's CEF (different transport, same discipline).
