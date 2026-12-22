## MODIFIED Requirements

### Requirement: Backend reference code keeps the promises its text makes

Code published by `observability`, `python-rest-api`, `backend-resilience`, `api-resilience-testing` and
`log-event-collector` SHALL do what the text beside it states when it is executed on the versions the skill declares. A
result that depends on the language version SHALL be published per version. Reliance on a framework-internal key SHALL be
named in the text together with the test that protects it. Two skills that describe the same health state SHALL give it the
same rule.

#### Scenario: The metric label keeps the router prefix

- **WHEN** the published middleware serves the same path under `/api/v1` and `/api/v2` through `include_router`
- **THEN** `/metrics` carries one series per prefix, the raw path appears nowhere, and an unhandled exception is counted
  with status 500

#### Scenario: Errors raised by the framework use the envelope

- **WHEN** a service with the published handlers receives an unknown path, a wrong method, an invalid body or an
  unhandled exception
- **THEN** each answer carries the published error envelope

#### Scenario: A value the type cannot hold is an input error

- **WHEN** a request leads to a `DataError`, a `decimal.InvalidOperation` or an `OverflowError`
- **THEN** the published handlers answer 400 in the envelope, not 500

#### Scenario: The KV client never raises on a fast bad answer

- **WHEN** the KV store answers 200 with a body that is not a KV answer
- **THEN** the published client returns the fallback and does not cache the failure

#### Scenario: The validator self-test survives a new probe date

- **WHEN** a skill used by the self-test is probed again and its recorded date changes
- **THEN** every mutation that edits that date still plants its defect and is detected

#### Scenario: A burst against a dead dependency sends one probe

- **WHEN** 200 callers ask the published KV client for one key at the same time and the store is unreachable
- **THEN** one request is attempted, every caller receives its own fallback, and the time until the next attempt is
  jittered

#### Scenario: A burst against a healthy dependency shares the live answer

- **WHEN** 200 callers ask for one uncached key at the same time and the dependency answers
- **THEN** one request is made and every caller receives the live value, never the fallback

#### Scenario: A service running on fallbacks stays in rotation

- **WHEN** a reader looks up readiness in `backend-resilience` and in `observability`
- **THEN** both say that it stays green while the fallbacks can answer, that it fails only for a needed dependency with no
  fallback, and that the detailed health endpoint reports the degraded state

#### Scenario: An event whose dispatch failed is sent again

- **WHEN** the published collector fails to dispatch an event and is restarted, with or without a newer log file present
- **THEN** the event is sent again from the saved byte offset with the same key, and no event after it is lost

#### Scenario: A refused event does not block the ones behind it

- **WHEN** the backend refuses one event for its content, or answers it with 500 past a stated time, while it accepts others
- **THEN** the event is kept in a separate file with its raw line, a log line carries the running count, and the collector
  goes on; an outage holds the queue instead

#### Scenario: The same event of two boots stays two events

- **WHEN** the monitored server starts twice and each start writes the same line to its own log file
- **THEN** the published event keys differ, both events are sent, and reading one file again sends neither a second time

## ADDED Requirements

### Requirement: An example that acts on a running system keeps the safety rule its skill states

An example that pushes, reverts, writes or repeats a request SHALL apply the safety rule its own skill states, in the code
that is copied and not only in the text beside it. A rollback SHALL act only on what its own run recorded, by id. A request
that changes state SHALL be sent once unless it carries an idempotency key, and a retry SHALL have a jittered wait and a
total deadline. Such an example SHALL be executed before publication, in a throwaway environment.

#### Scenario: The rollback leaves an unchanged repository alone

- **WHEN** the published rollback of `k8s-tune-resources` runs after a run that changed some repositories and not others
- **THEN** each recorded commit that reached its remote is reverted by id, and a repository with no recorded commit keeps
  its last commit

#### Scenario: The rollback meets work that came after the run

- **WHEN** somebody pushed a commit to a changed repository after the run
- **THEN** the rollback reverts only the commit of the run and keeps the later one, or reports a conflict and pushes nothing

#### Scenario: A write is not repeated

- **WHEN** the published HTTP client of `fivem-fallback` sends a write without an idempotency key and gets a 5xx or no answer
- **THEN** the write is sent once and the caller receives the failure

#### Scenario: A retry ends on time

- **WHEN** a read, or a write with an idempotency key, keeps failing
- **THEN** the attempts are separated by a jittered wait and the caller receives the failure within the stated total deadline
