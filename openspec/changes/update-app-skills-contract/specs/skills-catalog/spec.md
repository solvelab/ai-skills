## ADDED Requirements

### Requirement: The React client and the Python API skills share one tested contract

The reference code of `react-api-client` SHALL compile in strict mode and SHALL work unchanged against a service built
from the reference code of `python-rest-api`. A change to the envelope in one skill SHALL be checked against the other.

#### Scenario: A validation error reaches the form

- **WHEN** the service rejects a body with 422
- **THEN** the client raises a typed error whose `fields` maps each rejected field to its message

#### Scenario: Concurrent expired tokens

- **WHEN** several requests receive 401 at the same time
- **THEN** the client refreshes once, repeats each request once with its original body, and logs out only if that fails

#### Scenario: A canceled request is not an outage

- **WHEN** the application aborts its own request
- **THEN** the typed error says it was canceled and not that the network is down

#### Scenario: Payload drift

- **WHEN** a successful response misses a field or carries the wrong type
- **THEN** the domain parser throws

### Requirement: Backend examples hold on the databases and inputs their text names

A backend example SHALL do what the sentence next to it promises on every database that sentence names, and a helper
that guards against bad input SHALL not raise on it.

#### Scenario: At most one open row

- **WHEN** the partial unique index of `python-rest-api` is created in Postgres or in SQLite
- **THEN** a second open row for the same player is refused and a new one is accepted after the first is closed

#### Scenario: A remote number that is not a number

- **WHEN** `clamp_num` receives NaN, infinity or an integer too large for a float
- **THEN** it returns the default

#### Scenario: Generated Helm values trace back to the source

- **WHEN** an example of `helm-migration` shows a generated field
- **THEN** the field is in the source manifest or is named as a default of the chart template
