## MODIFIED Requirements

### Requirement: Game skills agree with the source of the project they describe

Configuration keys, call signatures and runtime behaviour published by `fivem-fallback`, `fivem-lua`,
`fivem-nui-react`, `assettoserver-ops`, `assettoserver-plugin` and `assettoserver-csp-lua` SHALL match the source of the described project
at the version the skill pins. A rule a project adopted without a recorded cause SHALL be labelled a house rule, not a
limit of the host, and every skill that repeats the rule SHALL carry the same label. A text that says a script or
an orchestrator catches a mistake SHALL name only the mistakes it was seen to catch.

#### Scenario: A configuration key exists at the pinned tag

- **WHEN** a key cited for `extra_cfg.yml` is looked up in the AssettoServer source at the pinned tag
- **THEN** it resolves to a declared property

#### Scenario: A NUI callback reaches the server through a net event

- **WHEN** the published NUI example runs with client and server as separate runtimes
- **THEN** a healthy backend answers the UI once, and a failing backend or a lost answer reaches the UI as an explicit
  error

#### Scenario: A request without a response is retried

- **WHEN** the runtime reports status `0` to the published HTTP client
- **THEN** the client retries within its bound, while a 4xx is returned after one attempt with its error body

#### Scenario: A house rule is not published as a host limit

- **WHEN** a reader looks up dependency injection in command modules in `assettoserver-plugin` or in the .NET track of
  `bug-hunter`
- **THEN** both say the host supports it and that the ban is a house rule

#### Scenario: A plugin build with no detected framework stops

- **WHEN** the published plugin project is restored, built or published without the framework of the upstream host
- **THEN** it fails before compiling, with a message that names the property and where to read it, and no fallback version
  is used

#### Scenario: The slot checklist says what the validator does not see

- **WHEN** an `entry_list.ini` has a gap in the indexes, a `MODEL` outside `CARS`, or a traffic block without `AI=Fixed`
- **THEN** the checklist of `assettoserver-ops` says these are checked by hand, and names the mistakes the script refuses

#### Scenario: A resource with no boot entry stays silent

- **WHEN** a resource is running on a server and has no entry in the declared boot order
- **THEN** `fivem-lua` says it never starts its gameplay loop and that no error is printed, in the skill and in its reference

#### Scenario: A NUI receipt is not a success

- **WHEN** the published NUI bridge answers a callback before the action runs
- **THEN** the reply says only that the message was received, and the text says how the outcome reaches the UI

### Requirement: Backend examples hold on the databases and inputs their text names

A backend example SHALL do what the sentence next to it promises on every database that sentence names, and a helper
that guards against bad input SHALL not raise on it. The body and the status codes of an API reference SHALL be the ones its
`SKILL.md` lists, and a generated Helm example SHALL render with the chart template it is written for, with no field that
the template does not read.

#### Scenario: At most one open row

- **WHEN** the partial unique index of `python-rest-api` is created in Postgres or in SQLite
- **THEN** a second open row for the same player is refused and a new one is accepted after the first is closed

#### Scenario: A remote number that is not a number

- **WHEN** `clamp_num` receives NaN, infinity or an integer too large for a float
- **THEN** it returns the default

#### Scenario: Generated Helm values trace back to the source

- **WHEN** an example of `helm-migration` shows a generated field
- **THEN** the field is in the source manifest or is named as a default of the chart template

#### Scenario: An error body uses only the keys of its schema

- **WHEN** a service built from the `python-rest-api` reference raises each published exception, with and without extra
  information, `Decimal` values included
- **THEN** each answer has the status the skill lists, and its body validates against the published `ErrorResponse` with no
  extra key

#### Scenario: A deeply nested body has one documented answer per case

- **WHEN** a 2 KB body of nested brackets reaches an endpoint that rejects it, and one that accepts it and returns it
- **THEN** the first answers 422 and the second 400, as the text says, and none answers 500

#### Scenario: Ports have the shape the workload reads

- **WHEN** the published `ports` example of each workload kind, and every generated `values.yaml`, is rendered with the
  local chart template
- **THEN** `helm template` exits 0, the image is the one of the source, and no `protocol` is written where the template
  does not read it

#### Scenario: A source field with no place in the template is reported

- **WHEN** the source manifest has a field the chart template does not read
- **THEN** the skill says to report it as not migrated, and never to write it in `values.yaml`
