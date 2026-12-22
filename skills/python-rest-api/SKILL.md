---
name: python-rest-api
description: >-
  Conventions for Python REST APIs (FastAPI + pydantic v2), distilled from real solvelab production
  services. Use when creating or reviewing a Python API service — project layout, response envelope
  with centralized response codes, exception-handler registry (input errors are never raw 500),
  Field-constraint validation, tenant-isolation lookups, the async/sync lane rule for
  session-per-request DB access,
  pydantic-settings config, two-tier health endpoints, and the testing stack (SQLite unit fixtures,
  testcontainers integration marker, adversarial test naming, OpenAPI golden snapshot, Schemathesis
  fuzz gate). Also machine-to-machine service auth (named token catalog), domain-state idempotency
  with partial unique indexes, JSONB dialect variants, request size/depth limits, and out-of-process
  ingestion workers (UDP). The baseline that api-resilience-testing and bug-hunter assume. Do NOT
  use to test, break or audit an existing endpoint (that is `api-resilience-testing`).
metadata:
  author: solvelab
  version: 1.6.0
  category: backend
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---

# Python REST API conventions

Distilled from real production services (fabcost3d-backend-rest-api and siblings). Prescriptive: follow
these unless the project documents a deliberate exception.

## Stack

FastAPI, pydantic v2 + pydantic-settings, SQLModel/SQLAlchemy 2 + psycopg, structlog, httpx,
Python ≥ 3.12. The async lane installs `sqlalchemy[asyncio]`: since 2.1 `greenlet` is not a default
dependency and importing `sqlalchemy.ext.asyncio` without it fails. Dev: pytest (+pytest-asyncio,
pytest-cov), ruff, testcontainers[postgres], schemathesis, httpx2 (`TestClient` on starlette ≥ 1.6.0
warns that plain `httpx` is deprecated for it).

## Layout — strict layering

```
app/
  api/{dependencies.py, v1/{router.py, endpoints/*.py}}   # routers + DI wiring
  core/{config.py, exceptions.py, response_codes.py, logging.py, security.py}
  db/session.py                                           # engine + get_session dependency
  models/         # ORM entities (SQLModel)
  repositories/   # data access — one class per aggregate, generic BaseRepository[Model]
  schemas/        # pydantic DTOs — one file per resource
  services/       # business logic between routers and repositories
  main.py
tests/{conftest.py, test_*.py, integration/, golden/}
```

Flow is always **router → service → repository → DB**. Routers never touch the session directly;
services never build HTTP responses. Requests/responses use DTO triples per resource:
`XCreate` (required fields), `XUpdate` (all-`Optional`, default `None` — partial update), `XData`
(response, `from_attributes = True`).

## Response envelope + centralized codes

One error shape, defined once (`schemas/error.py`) and rendered by the exception handlers:

```python
class ErrorResponse(BaseModel):
    status: str = "error"
    code: str            # machine-readable, from core/response_codes.py
    message: str
    path: str
    details: Any | None = None
```

- All codes — success and error — live in `core/response_codes.py::ResponseCodes` as string constants
  (`NOT_FOUND`, `VALIDATION_ERROR`, `PRINTER_CREATED`, domain codes like `FILAMENT_STOCK_INSUFFICIENT`).
- Success mirrors the envelope with `status="success"` + `data`.
- Attach the documented error contract router-wide:
  `app.include_router(api_router, prefix="/api/v1", responses=COMMON_ERROR_RESPONSES)`.
- Drop-in implementation (envelope + full handler stack): `references/fastapi-envelope.md`.

## Error handling — input errors are NEVER a raw 500

Register handlers in `main.py`; each maps a failure class to the envelope:

| Exception | Status | Why |
|---|---|---|
| `AppException` subclasses | its own | typed business errors raised by services |
| `RequestValidationError` | 422 | pydantic input rejection |
| `IntegrityError` (unique/FK/not-null) | 409 | driven by request data, not a server fault |
| `DataError`, `decimal.InvalidOperation`, `OverflowError`, `RecursionError` | 400 | bad numeric/literal/nesting input |
| `SQLAlchemyError` | 500 | genuine DB fault |
| catch-all `Exception` | 500 | message hidden unless `APP_ENV == "dev"` |

Services raise the typed hierarchy from `core/exceptions.py` (`NotFoundException` → 404,
`BadRequestException` → 400, `ConflictException` → 409, `ValidationException` → 422,
`UnauthorizedException` → 401, `ForbiddenException` → 403) — never `HTTPException` directly.

## Validation

Every numeric knob gets an explicit `Field` constraint and a described default:
`Field(default=None, ge=1, le=128)`, `Decimal = Field(default=Decimal("0"), ge=0)`,
`str = Field(..., max_length=255)`. Optional tuning fields default to `None` so downstream defaults
aren't silently overridden.

## Request limits — the framework sets none by default

The stock stack accepts a body of any size and any nesting depth, so "input errors are never a raw
500" is false until you add two guards. Measured on fastapi 0.141.1 / pydantic 2.13.4 and again on
fastapi 0.168.0 / pydantic 2.14.4, Python 3.12 and 3.14:

| Input | Stock behavior | Must be |
|---|---|---|
| 2 KB body of nested brackets (`"[" * 1000 + "]" * 1000`) | **500** (`RecursionError`) | 422 or 400, see below |
| 20 MB flat JSON body | **200** (fully buffered) | 413 |

A 2 KB unauthenticated request that returns a 500 is a denial-of-service primitive, not an edge case.
Both guards are additive and were verified to leave the happy path at 200:

```python
class BodyLimit(BaseHTTPMiddleware):                 # -> 413 before anything is parsed
    async def dispatch(self, request: Request, call_next):
        cl = request.headers.get("content-length")
        if cl and int(cl) > settings.MAX_BODY_BYTES:
            return JSONResponse(error_envelope(RC.PAYLOAD_TOO_LARGE), status_code=413)
        return await call_next(request)

@app.exception_handler(RecursionError)               # -> 400, not the catch-all 500
async def too_deep(request: Request, exc: RecursionError): ...
```

With the handlers of `references/fastapi-envelope.md`, the nested body gets **422** `VALIDATION_ERROR` when
the endpoint's schema rejects it, because that handler does not echo the input, and **400**
`PAYLOAD_TOO_DEEP` when the endpoint accepts it and the recursion happens later, for example while returning
it. A body so deep that the JSON parser gives up is a 400 `BAD_REQUEST`. A test asserts the code of its own
case; none is a 500.

Set `MAX_BODY_BYTES` from the largest legitimate payload, not from a round number, and enforce it at
the reverse proxy too (`client_max_body_size`) so the app never buffers what it will reject. A
chunked request has no `Content-Length` — cap the stream read as well when any endpoint accepts one.

On fastapi ≥ 0.164.0 pass `FastAPI(max_body_size=settings.MAX_BODY_BYTES)` instead of the middleware
(also accepted by `APIRouter`, `include_router` and a path operation): it counts the bytes read, so
it covers the chunked case too. A request rejected on its `Content-Length` gets a plain-text 413,
outside the envelope.

## Outbound calls

Every call this service makes to another service, KV store, or third-party API carries an explicit
timeout and a bounded retry policy. Doctrine, including the deadline budget and the negative-cache
rules: `backend-resilience`. An outbound call with no timeout inside a request handler converts a
dependency's slowdown into this service's outage.

## Tenant isolation (BOLA/IDOR)

Repository lookups for user-owned resources always take the pair — `find_by_id_and_user(id, user_id)` —
and services raise `NotFoundException` (not `ForbiddenException`) when the resource belongs to someone
else, so existence is not leaked. Regression-tested in `tests/test_bola_guards.py`-style suites.

## Async or sync — pick one lane per endpoint

**Never `async def` + a synchronous `Session`.** A blocking call inside an `async def` handler holds
the event loop for its whole duration, so the worker stops serving every other request until it
returns. Measured with 10 concurrent 50 ms "queries" (`asyncio.gather`, Python 3.14): a blocking call
inside `async def` took **501 ms** — perfectly serialized, ~10x the cost of one — against **50 ms**
awaited. **10x**, and it grows with concurrency.

Two coherent lanes; a service may use both, but never mix them inside one endpoint's call path:

| Lane | Endpoint | Session | Why it works |
|---|---|---|---|
| **Sync** (default) | `def` | `Session(engine)` | FastAPI runs a `def` endpoint in a threadpool — the loop is never blocked |
| **Async** | `async def` | `AsyncSession` | nothing blocks; every I/O is awaited |

The sync lane is the right default: it is the cheaper migration, it is what the DB section below
prescribes, and a threadpool handler is not a compromise. Reach for the async lane when the endpoint
is I/O-bound on more than the database (fan-out to several services, streaming), and then commit to it
end to end.

**The trap is the mixed lane, and it is easy to fall into**: the middleware and exception handlers this
skill prescribes are `async def` (Starlette requires it of `dispatch`; exception handlers may be
either). That does not make your endpoints async. Read the endpoint's own signature before choosing a session type.

Async lane, the parts that change:

```python
engine = create_async_engine(settings.database_url, pool_pre_ping=True, pool_size=..., pool_recycle=...)
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False)

async def get_session() -> AsyncIterator[AsyncSession]:
    async with AsyncSessionLocal() as session:
        yield session
```

Repositories become `async def` and `await session.execute(...)`; `session.commit()` becomes
`await session.commit()`. In `tests/conftest.py` the fixture becomes async and `pytest-asyncio` needs
`asyncio_mode = "auto"` in the pytest config, or every unmarked async test fails with "async def
functions are not natively supported".

**The failure mode that survives a green suite**: a test fixture that overrides `get_session` with a
*sync* session against SQLite keeps passing, because a single test never has concurrency. The block
only appears under load, in production. If you are on the async lane, the override must be async too.

Verified against `SQLAlchemy 2.1.10`, `SQLModel 0.0.50`, `psycopg 3.3.10`, `Alembic 1.20.1`,
`testcontainers 4.15.0` and `pytest-asyncio 1.5.0`. Probed on 2026-12-12 on Postgres 17.11 and SQLite: both
lanes, the partial index and the row lock below, the JSONB variant, and the handlers of
`references/fastapi-envelope.md` (unique, foreign key and check → 409; oversized number and NUL byte → 400).

Outbound calls follow the same rule — `backend-resilience` ships `safe_call` and `safe_call_async` for
exactly this reason. The DB half and the HTTP half of one request must be in the same lane.

## DB & transactions

- **Sync lane** (see above): `Session(engine)` per request via the `get_session` dependency; engine with `pool_pre_ping=True`,
  bounded pool (`pool_size`/`max_overflow`), `pool_recycle`.
- Atomicity by transaction scoping: validate → mutate → **one** `session.commit()` per request. No
  partial commits mid-operation.
- **Domain-state idempotency for "at most one open X" semantics** (one open session per player,
  one active loan per user): enforce it in the DATABASE with a partial unique index whose columns are
  exactly the "per" of the sentence — adding `session_id` here would let one player hold two:

  ```python
  is_open = sa.text("disconnected_at IS NULL")
  op.create_index("uq_open_session", "sessions", ["player_id"], unique=True,
                  postgresql_where=is_open, sqlite_where=is_open)
  ```

  Without `sqlite_where` the index is total on SQLite, and the unit tests refuse a legitimate reopening.
  Declare the same index in the model when tests create tables from metadata. Then make the create
  endpoint idempotent: return the existing open row if found; on a concurrent-race `IntegrityError`,
  `rollback()` and re-read the winner instead of failing:

  ```python
  try:
      self.repo.add(row); self.session.commit()
  except IntegrityError:
      self.session.rollback()
      existing = self.repo.get_open(payload.player_id)
      if existing is not None:
          return existing
      raise
  ```

  The close endpoint is idempotent too (closing a closed row is a no-op). Header-nonce idempotency
  keys are for paid client mutations; domain-state idempotency is for presence/lifecycle facts.
- **Pessimistic mode for contended state** (money, stock, debts — anywhere a lost update costs
  something real): repositories expose `get_for_update()` / `for_update: bool` params
  (`SELECT ... FOR UPDATE` via `with_for_update()`), and `commit: bool = True` flags so callers can
  **stage** (`add`+`flush`) inside a larger atomic section. Compose with `session.begin_nested()`
  (SAVEPOINT) + locks + staged writes + one final `session.commit()`. Simple CRUD stays optimistic;
  reach for locks only where two concurrent writers can both "win".
  Known limit: `FOR UPDATE` is a no-op on SQLite — concurrency is only truly validated against
  Postgres; state that limit in the test.
- Migrations: services with real schema evolution use **Alembic** (`alembic upgrade head` at boot via
  the entrypoint). Small fixed-schema services may deliberately skip it (`create_tables()` + additive
  column sync at startup) — pick one mode explicitly, don't half-adopt.

## Config

`pydantic_settings.BaseSettings` with `SettingsConfigDict(env_file=".env", case_sensitive=False,
extra="ignore")`; env vars grouped by domain prefix (`APP_*`, `POSTGRES_*`, `JWT_*`, ...);
`database_url` as a `@computed_field` that normalizes the driver. Never scatter `os.environ.get` calls
through business code.

## API surface

- Versioned prefix (`/api/v1`) even at small scale.
- Two-tier health: `GET /health` (liveness, no dependencies) and `GET /api/v1/health` (detailed,
  includes DB connectivity). The third state — serving, but on fallbacks — belongs in the detailed
  body: `observability`.
- Request correlation: one id per request bound to `structlog` for its lifetime, returned in the
  response header and propagated outbound. Rules and the middleware: `observability`.

## Testing

- `tests/conftest.py`: in-memory SQLite (`create_engine("sqlite://", poolclass=StaticPool,
  connect_args={"check_same_thread": False})`) injected via `app.dependency_overrides[get_session]`;
  fixtures build the object graph + `auth_headers` with a real token.
- **Autouse state-reset fixtures**: any module-level state (config caches, cooldown dicts, visitor
  maps) gets an autouse fixture that resets it between tests — otherwise test order starts mattering.
  Same for enforcement flags: an autouse fixture disables boundary auth by default so business-rule
  tests aren't masked by 401s (boundary tests re-enable it explicitly).
- Postgres-only column types need a SQLite shim in conftest:
  `@compiles(JSONB, "sqlite")` → render as `JSON` so models load in unit tests. Better: declare the
  variant at the model — `Column(JSON().with_variant(JSONB, "postgresql"))` — JSONB on Postgres,
  plain JSON on SQLite, no conftest magic.
- SQLite stores naive datetimes while Postgres returns aware ones — aggregation/window code that
  compares stored timestamps must normalize (`dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)`)
  or unit tests and production disagree on the same data.
- `integration` pytest marker: testcontainers + real Postgres, auto-skipped without Docker — catches
  dialect issues SQLite misses (UUID, NUMERIC precision, ALTER TABLE).
- Adversarial suites follow `bug-hunter`: `test_*_adversarial` / `test_bola_guards` /
  `test_input_error_handlers`, and each test docstring cites **how the bug was found** (skill/fuzzer)
  and why it matters.
- **OpenAPI golden snapshot**: `tests/golden/openapi_schema.json` diffed against `app.openapi()` with
  `info.version` normalized (release bumps must not churn the contract test); regenerate explicitly
  via `UPDATE_GOLDEN=1`.
- **Fuzz gate in CI**: Schemathesis against the live app (`--checks not_a_server_error`) — any 5xx
  fails the build before release/publish.

## Rollout-gated enforcement (log-then-enforce)

When adding a security boundary to a **live** API (service token, ownership checks), ship it behind an
enforcement flag that defaults to **log-but-allow**:

```python
def require_service_auth(x_city_token: str | None = Header(None)) -> None:
    ok = bool(token) and hmac.compare_digest(x_city_token or "", token)
    if not ok:
        logger.warning("service_auth_failed", enforced=settings.SERVICE_AUTH_ENFORCED)
        if settings.SERVICE_AUTH_ENFORCED:
            raise UnauthorizedException(...)
```

- One release for clients to start sending the credential; flip the flag when logs show zero misses.
- Health endpoints stay exempt (probes have no credentials).
- Same pattern for ownership: `assert_owns(owner_id, actor_id, enforced=settings.OWNERSHIP_ENFORCED)`,
  with the actor resolved **server-side** from the session (never from the payload).
- The flag is temporary: remove it (enforce unconditionally) once the rollout completes.

## Service-to-service auth — named token catalog

When the callers are machines (game servers, collectors, sibling services), not users:

- One header (e.g. `X-Service-Token`) checked by a dependency; tokens come from a **named catalog**
  env var — `API_TOKENS=collector:tok1,game-server:tok2` — parsed leniently (skip malformed
  entries with a warning), optionally plus a `legacy` single-token var during migration.
- Compare with `hmac.compare_digest` (constant-time); on success return a typed
  `AuthPrincipal(integration=name)` so handlers know WHO called.
- **Log only the integration name, never the token** — `logger.info("auth_ok", integration=...)`.
- `ensure_auth_configuration()` runs at app import/boot and **fails startup** when enforcement is
  on but no tokens are configured — a boot crash beats an API that silently accepts everything.
- The same catalog + `authenticate_token()` is transport-agnostic: reuse it for non-HTTP inputs
  (a `token` field inside a UDP JSON datagram) instead of inventing a second credential scheme.
- Pairs with rollout-gated enforcement above: `AUTH_ENFORCED=false` logs
  `auth_not_enforced` and allows, until logs show every caller sends a valid token.

## Out-of-process ingestion workers

High-volume or lossy inputs (UDP telemetry, queues) run as a **separate process**
(`python -m app.workers.udp_collector`), never inside the HTTP runtime — but share the SAME
service layer (`EventService.ingest_event`) so validation and persistence rules exist once.
Worker hardening rules:

- Gate datagram/message size before parsing (`len(data) > max_bytes` → reject).
- Authenticate with the shared token catalog (field in the payload for UDP).
- **The worker never crashes on bad input**: known errors log a warning and drop; the handler ends
  with `except Exception: # worker must not crash on bad datagrams` — one hostile packet must not
  take ingestion down. Crash-on-bad-input is acceptable for HTTP (the framework contains it), not
  for a datagram loop.

## Lint / format

Ruff: `target-version` matching the runtime, `line-length = 100`, `select = ["E","F","I","W"]`; every
`ignore` entry carries a one-line justification comment (e.g. `E711`/`E712` required by SQLAlchemy
`== None` filter idiom). `ruff check` + `ruff format --check` in CI.

## See also

- `code-locale` — route paths, query params, envelope field names, DB tables and columns, and error-code constants are English even when the repo's prose is not; a domain term with no faithful translation is kept only when the item's glossary lists it.
- `api-resilience-testing` — the negative/fuzz/contract methodology this baseline is tested against.
- `bug-hunter` — per-change adversarial rite; its pytest track, the file
  `skills/bug-hunter/references/track-python-pytest.md` in the `bug-hunter` skill, assumes this stack.
- `tdd` — when the test is written relative to the code, for a repo that runs the red-green cycle;
  its pytest track links this stack rather than repeating it.
- `backend-resilience` — fallback/negative-cache doctrine for calls this service makes to others.
- `conventional-commit` — commit format used by these services' semantic-release pipelines.
- `react-api-client` — the frontend counterpart consuming this envelope/code registry.
- `log-event-collector` — the log-tailing sidecar pattern that feeds a generic event-sink endpoint
  in this kind of service.
