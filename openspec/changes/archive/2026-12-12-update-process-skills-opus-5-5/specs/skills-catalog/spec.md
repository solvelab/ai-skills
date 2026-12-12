## ADDED Requirements

### Requirement: Backlog skills delegate reading by the delegation tests

The `backlog` and `execute-backlog` skills SHALL have the calling loop read the repository itself by default, and SHALL
prescribe an Explore subagent only when the reading passes the three tests of `agent-delegation`. They SHALL link to
those tests and not restate them.

#### Scenario: A short reading stays in the calling loop

- **WHEN** a handful of searches covers the context an item needs
- **THEN** neither skill instructs the assistant to spawn a subagent

#### Scenario: A wide reading may be delegated

- **WHEN** the reading passes the three tests, such as one sweep per candidate repository of a workspace
- **THEN** the skill allows one subagent per repository, in parallel

### Requirement: Process skills state facts that hold for current tools

The board recipe, the minimum client version and the model prices published by `backlog`, `execute-backlog` and
`claude-statusline` SHALL hold for the tools they name. The declared minimum version SHALL be the release that
introduced the newest flag or field the skill uses. A mirrored price table SHALL carry the date it was checked.

#### Scenario: The board recipe finds a card on a large board

- **WHEN** the recipe looks up the newest issue on a Project with more than 30 items
- **THEN** it returns that card

#### Scenario: Each current model gets its own price

- **WHEN** the status line renders a session of a model listed in the table
- **THEN** the input and output shares follow that model's input, output and cache-read prices

#### Scenario: A more specific model name is not priced as its predecessor

- **WHEN** the model name contains the name of an earlier model, as "Opus 5.5" contains "Opus 5"
- **THEN** the price of the more specific name is used
