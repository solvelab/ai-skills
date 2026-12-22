---
name: log-event-collector
description: >-
  Doctrine for building a log-tailing event collector — a sidecar that tails an application or game
  server's text logs, parses lines into normalized events, and ships them to a backend API.
  Distilled from a production collector for an Assetto Corsa server, but stack-agnostic. Use when
  building or reviewing a log tailer, log-to-event parser, file offset persistence, log rotation or
  truncation handling, partial-line reads, multi-line event correlation, backpressure, shutdown flush,
  or idempotency/dedup keys for shipped events. Do NOT use for configuring log aggregation stacks
  (Loki, Fluentd, Filebeat), for the API that receives the events (that is python-rest-api), or for
  metrics/APM instrumentation of the monitored application.
metadata:
  author: solvelab
  version: 1.2.0
  category: backend
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---

# Log-tailing event collector

> **Verified against**: `Python 3.11.2` (standard library only). Probed on 2026-09-05: the
> atomic state write lands through `os.replace` with no `.tmp` left behind. Probed on 2026-12-22 on Python
> 3.11 and 3.14, with a stubbed parser and backend and a new process per restart: the tailing block sent
> every event after a failed dispatch and a restart, also with two newer log files present; a process killed
> between accept and save sent one event twice with one key; an event always refused was set aside and
> the next ones arrived; a half-written line and an invalid byte kept byte offsets exact. The parser excerpt is not
> runnable by design. No tailer was run against a live server here; the doctrine is stack-agnostic
> and pins nothing else.

When a system you can't modify (game server, third-party daemon) only exposes its life in text
logs, ship a **collector sidecar**: tail the log, parse lines into normalized events, POST them to
a backend. Distilled from a production collector (Python 3.12, stdlib-only) for an AssettoServer
racing server. Prescriptive: follow these unless the project documents a deliberate exception.

The whole design answers one question: **what happens on restart, rotation, crash, or replay?** A
collector that only works on a fresh, ever-growing log file is a prototype.

## Layered layout — even for a sidecar

```
src/<collector>/
  parsers/         # regex patterns + line → ParsedEvent
  domain/          # event model
  services/        # poll loop, dispatch, shutdown
  infrastructure/  # log tailer, state store, backend client
  schemas/         # backend payload shaping
  core/            # config, logging, exceptions
tests/             # unit tests + golden log fixture
```

Keep it **dependency-free (stdlib-only) when the deploy target is a bare container** — `urllib`,
`re`, `json`, `signal` cover everything a collector needs, and the image stays a plain
`python:3.12-slim` with zero supply chain. When the runtime already ships an HTTP client, or the image
isn't yours to keep minimal, use it: the rule is *no new supply chain for the sake of ergonomics*, not
*stdlib at any cost*. `urllib` costs you connection pooling, per-phase timeouts and `Retry-After`
parsing — pay that deliberately, not by default.

## Tailing — offset in bytes, rotation-proof

- Persist the **byte offset** together with the name of the file it belongs to.
- **The saved offset moves only past settled lines**: the backend accepted the event, the line carries no
  event, or the event was refused and set aside. Move it when the line is *read* and a failed dispatch is
  never read again. Measured with the backend down for one scan: 3 events in the file, 0 ever delivered.
- **Only complete lines count** — never `handle.tell()` after iterating. A poll that lands mid-write
  consumes a half-line, ships a truncated event, and loses the remainder forever. Measured: one line
  arriving across two write flushes produced two bogus events and zero correct ones.
- **Open in binary and decode per line**, with `errors="replace"`: game logs contain player nicknames, and
  one bad byte must not kill the loop. A file opened as text has no byte offsets.
- **Finish the current file before the next one.** Servers start a new file per boot; jumping to the newest
  drops what the old one still holds. Only the first start takes the newest file. Sort by name alone when
  the name carries the boot time: a copy or a restore changes the mtime.
- **`parse` never raises and never consumes context.** A line it cannot read returns `None` and counts as
  unparsed, or it stops everything behind it. A held line is parsed again on each scan, so an entry of the
  `ParserContext` is removed only after its line is settled.

```python
READ_LIMIT = 1024 * 1024            # a writer that never emits "\n" must not grow the buffer
REFUSED = {400, 413, 422}           # this event is the problem: set aside at once
HOLD_500 = 600                      # seconds: a 500 is an outage, or one event that breaks the backend

def scan(path: Path, state: dict) -> bool:
    """One pass. True when no complete line is left in this file."""
    with path.open("rb") as handle:
        if state["offset"] > os.fstat(handle.fileno()).st_size:
            state.update(offset=0, held_since=0)    # truncated: without this, silence forever
        handle.seek(state["offset"])
        buf = handle.read(READ_LIMIT)
    cut = buf.rfind(b"\n")
    if cut < 0 and len(buf) < READ_LIMIT:
        return True                                 # at most a half-written line: offset unchanged
    if cut < 0:
        logger.error("line over %d bytes skipped: %s@%d", READ_LIMIT, path.name, state["offset"])
        state["offset"] += len(buf)
        save(state)
        return False
    for raw in buf[:cut].split(b"\n"):
        event = parse(raw.decode("utf-8", "replace").rstrip("\r"), path.name, state["offset"])
        if event and event["event_key"] not in seen:
            try:
                dispatch(event)
            except DispatchError as exc:            # .status is None when nobody answered
                state["held_since"] = state["held_since"] or time.time()
                breaks_backend = exc.status == 500 and time.time() - state["held_since"] > HOLD_500
                if exc.status not in REFUSED and not breaks_backend:
                    logger.warning("dispatch held at %s: %s", event["event_key"], exc)
                    save(state)
                    return False                    # hold here, with no time limit
                set_aside(event, exc, state)
            mark_seen(event["event_key"])
        state["offset"] += len(raw) + 1
        state["held_since"] = 0
        if event:
            save(state)
    save(state)
    return False

def set_aside(event: dict, exc: Exception, state: dict) -> None:
    with REFUSED_FILE.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps({"event": event, "error": str(exc)}) + "\n")
    state["refused_total"] += 1
    logger.error("event refused %s, %d so far, kept in %s", event["event_key"], state["refused_total"], REFUSED_FILE)

def poll(directory: Path, state: dict) -> None:
    logs = sorted(directory.glob("*.txt"), key=lambda p: (p.stat().st_mtime, p.name))
    current = directory / state["log_file"]         # "" on the first start
    if current in logs:
        following = logs[logs.index(current) + 1:]  # listed before the scan: then `current` is closed
        if not scan(current, state) or not following:
            return
        if current.stat().st_size > state["offset"]:
            logger.warning("unfinished last line dropped: %s@%d", current.name, state["offset"])
    elif state["log_file"]:
        logger.error("log deleted, maybe unfinished: %s", current)
        following = logs                            # may repeat events: same keys, the backend drops them
    else:
        following = logs[-1:]                       # first start
    if following:
        state.update(log_file=following[0].name, offset=0, held_since=0)
        save(state)
```

- `start_at_end` option (offset = file size when there is no stored state) so a fresh deploy doesn't
  replay hours of history into the backend.
- Truncating a file in place, or renaming it and reusing its name, destroys the lines not sent yet, and the
  start of the new content too if that passes the saved offset before the next scan. No collector can
  recover them: prefer a new file per rotation.

## State — one atomic JSON snapshot

Persist a single JSON document holding everything needed to resume: remote ids (`server_id`,
`session_id`), correlation maps (players by steam id, slots, open player-sessions), the processed
ring, `log_file` + `offset`, `held_since` and `refused_total`. Write atomically, always:

```python
tmp = self.path.with_suffix(".tmp")
with tmp.open("w", encoding="utf-8") as handle:
    json.dump(self.data, handle, indent=2, sort_keys=True)
tmp.replace(self.path)          # os.replace: atomic on POSIX
```

A crash mid-save must leave the previous state intact — a half-written state file is worse than a
stale one.

## Idempotency — deterministic event_key + bounded seen-set

- Every parsed event carries a deterministic `event_key` built from type + stable ids + **where the
  line sits in the log**: `f"player_connected:{steam_id}:{slot}:{log_file}:{line_offset}"`.
  A singleton event follows the same format: with a constant key (`"server_started"`) the seen-set drops
  the event of every boot after the first (measured: second boot not sent).
  Hashing the raw line instead collapses two genuinely distinct occurrences of a byte-identical line
  into one key and silently drops the second — measured with two identical reconnect lines. The key
  must be **stable** across a restart that re-reads the same bytes and **distinct** across two real
  occurrences; the byte offset is both, while each boot writes a new file. A server that reuses one file
  name brings the same name and offset back after each truncation: there, add the line's timestamp.
- The seen-set is a **`set` for lookup plus a `deque(maxlen=N)` for the bound** — persist the deque,
  rebuild the set on load. A plain list is O(n) per check (measured 37x slower at N=1000) and grows
  unbounded the moment someone forgets the slice.
- **Size the window against the worst replay, not the happy one.** The rotation guard
  (`offset > size → offset = 0`) can re-read an entire file, so a file with more lines than N replays
  straight past the dedup window. Either size N above the largest expected file, or make the backend
  the idempotency authority (unique index on `event_key`) and treat the local ring as an optimization.
  State which one the project chose.
- Dispatch failure is **non-fatal**: log it, do NOT mark the key as seen, and leave the offset where it is,
  so the next scan, or the next process, reads the same line again. Mark seen only what is settled.
- **Delivery is at-least-once.** A crash between the backend's accept and the save sends one event again,
  with the same key, and the local ring cannot know. The unique index on `event_key` is what drops it.

## Multi-line correlation — in-memory ParserContext

Real events span lines: the "attempting to connect" line has the IP/port, the later "has
connected" line has the slot and car. Keep a `ParserContext` with maps
(`attempts_by_steam_id`, `players_by_slot`) that early lines populate and later lines consume:

```python
# excerpt — not a complete module; shown inside the parser loop
if match := patterns.CONNECTED_RE.match(message):
    data = match.groupdict()
    attempt = self.context.attempts_by_steam_id.get(data["steam_id"], {})
    payload = {..., "ip": attempt.get("ip"), "port": attempt.get("port")}
```

Anchor regexes with `^...$` and named groups; strip the timestamp/level prefix with a dedicated
prefix regex first so the pattern set matches the message body only.

## Shutdown flush — close what you opened, exactly once

Trap SIGTERM/SIGINT. On stop, before exiting:

1. Close every open entity you created upstream (e.g. PATCH each open player-session with a
   synthetic disconnect: `raw_line: "collector shutdown flush"`,
   `disconnect_reason: "server_stopped"`).
2. Emit the terminal event (`server_stopped`) **exactly once** — guard with a boolean plus a
   session-scoped `event_key`; skip if no `server_id` was ever registered.
3. Per-entity flush failures are logged and skipped, never abort the flush loop. These events have no log
   line to be read again: keep the entity open in the saved state, and the next start closes it.

Without this, every deploy leaves phantom "online" players in the backend.

## Backend client — small, honest, testable

- Retry policy follows `backend-resilience` (bounded attempts, exponential backoff + **jitter**, one
  overall deadline). Collector specifics: retry **connection** errors plus 429/502/503/504, honoring
  `Retry-After`; every other 4xx raises immediately with the body in the message — it is a contract
  problem, not a blip. State the worst case next to the config: `attempts x timeout + backoff` must
  stay under the poll interval, or the tailer falls behind while it retries (a 3x10s policy with
  linear backoff is already 33s of blocked loop).
- Every failure raises one `DispatchError` with the `status`. 400, 413 and 422 set the event aside. Anything
  else holds the queue, 401/403/404 included: a wrong token or URL would hit every event. A 409 on
  `event_key` means the backend already has it: accepted.
- Service auth = one header (e.g. `X-Drivezone-Token`), added only when configured.
- Unwrap the backend envelope at the client boundary (`data.get("data", data)`) so the rest of the
  collector never sees transport shape.
- `--dry-run` mode: log the would-be request and return a deterministic fake id
  (hash of method+path+payload) — lets you replay a whole log offline and inspect the event stream.

## Event contract — version it from day one

Every payload carries `source` (which collector), `event_version: 1` (forward-compat knob),
`occurred_at` (parsed from the log timestamp, not "now"), and preserves the raw line in
`payload.raw_line` — when a parser bug is found later, the raw material to re-derive is already
in the backend. Ship to one generic endpoint (`POST /api/v1/events`); let the backend normalize.

## Backpressure — the backend is the slow part

The poll loop and the dispatcher must not be the same unbounded loop. Keep a **bounded** in-memory
queue between "lines parsed" and "events shipped"; when it fills, **stop tailing** and leave the offset
where it is, rather than dropping events or growing memory — the log file on disk is the buffer, and a
better one than RAM. With a queue there are two positions: the read position stays in memory, and the
saved offset is still the end of the last settled line, in order. Batch dispatch when the backend offers a batch endpoint: per-event POSTs cap
throughput at one round-trip per event and multiply the auth/TLS cost.

## The collector's own observability

A collector that silently falls behind is worse than one that crashes. Expose at minimum: **lag**
(`file_size - offset`, plus the size of every newer file, in bytes), events parsed / shipped / failed since boot, **events set aside** (alert on
any increase: they wait in `REFUSED_FILE` for a person to fix and resend), last successful dispatch
timestamp, and **unparsed-line count**. A rising unparsed-line count is the detector for the top risk
this skill names below — the upstream changing its log format — and without it that risk is only
discovered when someone notices missing data.

## Testing

- **Golden fixture**: a captured real log file in `tests/fixtures/`; the parser test asserts the
  exact event list it must produce. This file IS the spec of the upstream log format — when the
  upstream changes its logging, the fixture diff shows exactly what broke.
- Unit-test the nasty paths by name: a dispatch that fails before a restart, a new log file while events are
  pending, an event always refused, truncation (`offset > size`), `start_at_end`, dedup on replayed lines, classification taxonomies (e.g. collision type
  `player_player`/`player_traffic`/`player_environment`), shutdown flush emitting exactly one
  terminal event.
- Plain `unittest`/stdlib runner is fine — mirror the no-dependency rule of the runtime.

## Known limits (state them, don't hide them)

A regex-on-text collector depends on the upstream's log format — pin the upstream version next to
the fixture, and treat log-format changes as breaking. If the upstream offers a structured
protocol (UDP plugin API, shared memory), that is a separate ingestion path with its own contract,
not a patch to this one.

## See also

- `code-locale` — event type names and dedup-key field names are English even when the repo's prose is not; a domain term with no faithful translation is kept only when the item's glossary lists it.
- `lean-code` — the stdlib-only rule above is a stack instance of a general rung ("already-installed
  dependency solves it? never add a new one for what a few lines can do"); the general dependency-restraint
  rung and the rest of the ladder live there.
- `python-rest-api` — the receiving API's conventions (generic event sink, envelope, service
  tokens).
- `backend-resilience` — the general doctrine for services calling unreliable dependencies; this
  skill is its narrow, log-shipping sibling.
- `assettoserver-ops` — running this collector as an opt-in compose profile with logs mounted
  read-only.
