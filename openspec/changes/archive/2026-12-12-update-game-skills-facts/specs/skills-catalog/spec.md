## ADDED Requirements

### Requirement: Game skills agree with the source of the project they describe

Configuration keys, call signatures and runtime behaviour published by `fivem-fallback`, `fivem-lua`,
`assettoserver-ops`, `assettoserver-plugin` and `assettoserver-csp-lua` SHALL match the source of the described project
at the version the skill pins. A rule a project adopted without a recorded cause SHALL be labelled a house rule, not a
limit of the host, and every skill that repeats the rule SHALL carry the same label.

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
