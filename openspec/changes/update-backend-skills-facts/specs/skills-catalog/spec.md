## ADDED Requirements

### Requirement: Backend reference code keeps the promises its text makes

Code published by `observability`, `python-rest-api`, `backend-resilience` and `api-resilience-testing` SHALL do what
the text beside it states when it is executed on the versions the skill declares. A result that depends on the
language version SHALL be published per version. Reliance on a framework-internal key SHALL be named in the text
together with the test that protects it.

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
