## ADDED Requirements

### Requirement: Tooling skills show what the tool prints today

Example output in a skill that ships a script SHALL be what that script prints for the example input, and a field a
skill documents SHALL carry the meaning the vendor documents for it.

#### Scenario: Status line example

- **WHEN** the example input of `claude-statusline` is piped to the shipped script
- **THEN** the output is the one the skill shows

#### Scenario: Shell without EPOCHSECONDS

- **WHEN** the shipped status line runs on a bash that has no `EPOCHSECONDS`
- **THEN** its git cache still expires

#### Scenario: A default that varies

- **WHEN** a skill depends on a browser setting whose default changed between measurements
- **THEN** it tells the reader to set the value and does not state a default
