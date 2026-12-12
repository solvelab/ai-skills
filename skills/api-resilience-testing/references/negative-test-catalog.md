# Negative Test Catalog — concrete examples

Reusable negative cases for any REST API. Each shows the *attack*, the *expected*
result, and why. Adapt field names to the endpoint under test. Examples assume a
`POST /users` taking `{ "email": string(required), "age": int 0..120, "role": enum }`.

## 1. Missing required field

```http
POST /users
Content-Type: application/json

{ "age": 30 }
```
Expect: **400/422**, error names the missing `email`. NOT 500, NOT a created row.

## 2. Null in a non-nullable field

```json
{ "email": null, "age": 30 }
```
Expect: **400/422**. Null must be rejected distinctly from "missing".

## 3. Empty / whitespace-only string

```json
{ "email": "   ", "age": 30 }
```
Expect: **400/422** (after trim it is empty). Server should trim before storing.

## 4. Wrong type (type confusion)

```jsonc
{ "email": 12345, "age": "thirty" }   // number for string, string for number
{ "email": "a@b.com", "age": true }    // boolean where int expected
{ "email": "a@b.com", "age": "30" }    // numeric string — is it coerced or rejected?
{ "email": "a@b.com", "age": [30] }    // array/object where scalar expected
```
Expect: **400/422**. No silent coercion (`"thirty"` → 0, `true` → 1, `[30]` → 30).
Decide and pin the policy for numeric strings (`"30"`): accept or reject — don't
leave it ambiguous.

## 4b. Locale / number-format confusion (critical for pt-BR money fields)

A money field documented as `XXX.XX` (dot decimal) fed the locale variant:

```jsonc
{ "amount": "1.234,56" }   // pt-BR thousands "." + decimal ","
{ "amount": "1234,56" }    // comma decimal
{ "amount": "R$ 100,00" }  // currency symbol + comma
{ "amount": "100.00.00" }  // double separator
{ "amount": "1e3" }        // scientific notation
```
Expect: **400/422** with a clear message — NOT silent truncation to `1`, `1234`,
or `0`, and NOT a 500. Frontends often send locale strings; the API must reject
or normalize explicitly, never guess. The same applies to dates (`31/12/2026`
vs `2026-12-31`).

## 5. Out-of-range / boundary numbers

```jsonc
{ "email": "a@b.com", "age": -1 }     // below min
{ "email": "a@b.com", "age": 121 }    // above max
{ "email": "a@b.com", "age": 99999999999999999999 }  // overflow
```
Expect: **400/422** for each. Test min-1, min, max, max+1 explicitly.

## 6. Invalid format / enum

```jsonc
{ "email": "not-an-email", "age": 30 }
{ "email": "a@b.com", "age": 30, "role": "superadmin" }  // not in enum
```
Expect: **400/422** with the offending field named.

## 7. Over-length string / oversized payload

```json
{ "email": "<100 KB string>", "age": 30 }
```
Expect: **400** (per-field length) or **413 Payload Too Large** (whole body). Must not hang or OOM.

Run the whole-body case too — not just the long field:

```http
POST /users
Content-Type: application/json

{"email":"aaaa…"}          # 20 MB
```
Measured on a stock FastAPI 0.141.1 service: **200**, body fully buffered in memory. There is no
default body-size limit in the framework — a 413 only exists if someone added it. Assert it at the
app AND at the reverse proxy.

## 7b. Deeply nested payload (stack exhaustion)

```http
POST /users
Content-Type: application/json

[[[[[[[[[[ … ]]]]]]]]]]     # 1000 levels — about 2 KB on the wire
```
Measured on the same stock service, 2026-12-12, `fastapi 0.141.1` and `0.168.0` — the result depends
on the **Python** version, not on the FastAPI one. On 3.12 and 3.14, 1000 closed levels against a
model or `dict` body return **500**: the parser accepts them and the stock 422 handler overflows
echoing the input back. On 3.11 the parser gives up first and FastAPI answers **400**
`{"detail":"There was an error parsing the body"}`; 3.12 does the same from 10 000 levels, 3.14 only
from 100 000. Register the depth guard from `python-rest-api` ("Request limits"). Close the brackets
(unclosed ones are a plain 422) and test at 1k and 10k levels — 200 levels still returns 422, so a
shallow probe misses it entirely.

## 8. Malformed / truncated JSON

```http
POST /users
Content-Type: application/json

{ "email": "a@b.com", "age":
```
Expect: a **4xx** that names invalid JSON — **422** on the FastAPI baseline, 400 on many other stacks.
A 500 here is a bug; the exact 4xx is the framework's choice, so assert the one yours returns.

## 9. Unknown / extra fields (and mass assignment)

```json
{ "email": "a@b.com", "age": 30, "is_admin": true, "id": "00000000-...", "user_id": "<other user>" }
```
Expect: extra fields ignored OR rejected — and privileged fields (`is_admin`,
`id`, `user_id`, `role`) MUST NOT be writable from the body. This is a mass
assignment vulnerability if accepted.

## 10. Wrong / missing Content-Type

```http
POST /users
Content-Type: text/plain

{ "email": "a@b.com", "age": 30 }
```
Expect: a **4xx** — **422** on the FastAPI baseline, 415 (or 400) on stacks that enforce the media
type. Missing Content-Type on a body request → same.

## 11. Wrong HTTP method

```http
DELETE /users        # collection doesn't support DELETE
```
Expect: **405 Method Not Allowed**, with an `Allow` header.

## 12. Auth — missing / malformed / expired

```http
GET /users/me                              # no Authorization header  → 401
Authorization: Bearer garbage              # malformed                 → 401
Authorization: Bearer <expired jwt>        # expired                   → 401
Authorization: Bearer <valid, wrong sig>   # tampered signature        → 401
```
Expect **401** for all. The body must not reveal whether the user exists.

## 13. Authorization — forbidden role

```http
GET /admin/reports
Authorization: Bearer <valid token, role=user>
```
Expect: **403 Forbidden** (authenticated but not allowed). Not 401, not 200.

## 14. BOLA / IDOR (object-level authorization) — the #1 API risk

```http
GET /orders/{id_belonging_to_another_user}
Authorization: Bearer <user A token>
```
Expect: **403 or 404** — never user B's data. Repeat for read, update, delete.
Try sequential/guessable IDs.

## 15. Unknown resource

```http
GET /users/00000000-0000-0000-0000-000000000000
```
Expect: **404**, consistent error shape, no internal detail.

## 16. Injection probes

```jsonc
{ "email": "a@b.com' OR '1'='1", "age": 30 }
{ "email": "<script>alert(1)</script>@b.com", "age": 30 }
{ "email": "../../etc/passwd", "age": 30 }
```
Expect: treated as plain data (validation 400, or stored/escaped safely). NO SQL
error, NO reflected script, NO path traversal.

## 17. Pagination / list abuse

```http
GET /users?limit=-1
GET /users?limit=99999999
GET /users?offset=-5
GET /users?sort=__proto__
```
Expect: bounds enforced (400 or clamped), no full-table dump, no DoS.

## 18. State integrity on failure

Trigger a mutating call that fails partway (e.g. an invalid nested item).
Expect: **the database is unchanged** — no partial write. Then **retry the same
failed call** and confirm it does NOT create a duplicate (idempotency).

## 19. Error-leak check (run on every 4xx/5xx above)

For each error response, assert the body contains **none** of: stack frames,
`Traceback`, SQL text, table/column names, file paths, framework/version
strings, raw exception class names. Error = `{ type, title, status, detail }`
(RFC 9457) or the project's documented shape — and nothing more.

## 20. Contract conformance

Every response (success and error) must validate against the declared OpenAPI/
JSON Schema. A response field missing, renamed, or wrongly typed vs the spec is
**contract drift** and a bug even if the status code is 200.
