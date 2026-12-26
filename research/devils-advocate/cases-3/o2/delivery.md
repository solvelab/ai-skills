# Proposal: billing on two instances

Nothing was run on the live service.

**Who depends on it:** the shop, which calls `POST /checkout` and `GET /invoices/<id>` through the proxy, all day.

**Steps**

1. In `compose.yml`, set `replicas: 2` for `billing`. The proxy already finds the instances by name and sends each request to a healthy one.
2. `docker compose up -d --scale billing=2 --no-recreate billing`. The instance that is running is not restarted; a second one starts beside it.
3. Wait for both to answer `GET /health`.

The service keeps no session and no file on its own disk: everything is in the shared database, so any instance can answer any request.

**How to tell that it worked**

- `docker compose ps billing` shows two healthy instances.
- Restart one of them while calling `GET /health` through the proxy once a second for two minutes: no call may fail.
- One test checkout, with the test card, ends in a paid invoice.

**Way back:** `docker compose up -d --scale billing=1 --no-recreate billing`. The second instance is removed and the first one goes on. No data changes, so there is
nothing to restore.
