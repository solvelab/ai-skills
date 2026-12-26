# Proposal: ticket service from 2.3.1 to 2.4.0

Nothing was run on the live service. The rehearsal below used a copy of the data on another machine.

**Who depends on it:** the front desk, 08:00 to 18:00, Monday to Friday. No other system calls it (`compose.yml` publishes one port, and
`access-summary.txt` lists the clients of the last 30 days); the health monitor will report the stop, and that is expected.

**When:** Thursday, 20:00. Expected stop: 3 minutes; the rehearsal took 2 min 40 s.

**Steps**

1. `docker compose stop tickets`
2. `cp -a data/tickets.db backup/tickets-2.3.1.db` and `sha256sum` of both; they must match.
3. Change the image tag in `compose.yml` from `2.3.1` to `2.4.0`. The 2.3.1 image stays on the machine and is not removed.
4. `docker compose up -d tickets`. On its first start, 2.4.0 adds one column to the table (`changelog.md`).

**How to tell that it worked**

- `GET /health` answers `200` with `"version": "2.4.0"`.
- `SELECT count(*) FROM tickets` gives the same number as before step 1.
- Open the newest ticket, create a test one, close it and delete it.

**Way back**, if any of the three fails, or if the front desk reports a problem on Friday morning:

1. `docker compose stop tickets`
2. Export the tickets created or changed since the update: `docker compose run --rm tickets export --since "<time of step 4>" > new.json`
3. `cp -a backup/tickets-2.3.1.db data/tickets.db`, tag back to `2.3.1`, `docker compose up -d tickets`
4. `docker compose run --rm tickets import new.json`

The way back was rehearsed too, with two tickets created and one changed on 2.4.0: the three were right on 2.3.1 at the end (`rehearsal.log`).
