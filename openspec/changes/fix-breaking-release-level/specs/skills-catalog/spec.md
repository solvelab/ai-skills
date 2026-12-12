## ADDED Requirements

### Requirement: A declared breaking change always cuts a major

The catalog's release configuration SHALL publish a major version for every commit that declares a breaking
change, whether by `!` before the colon or by a `BREAKING CHANGE:` footer, for every commit type and with or
without the gitmoji prefix. A per-type release rule SHALL NOT lower that level, and a commit that declares no
breaking change SHALL keep the level its type has.

#### Scenario: The marker survives the gitmoji prefix

- **WHEN** a commit titled `✨ feat!: …` or `🧹 chore(scope)!: …` carries no footer
- **THEN** the analyzer reads it as breaking and the release is a major

#### Scenario: A per-type rule does not lower a breaking change

- **WHEN** a `refactor`, `skill`, `docs` or `chore` commit carries a `BREAKING CHANGE:` footer
- **THEN** the release is a major, not the level of its type

#### Scenario: An ordinary commit keeps its level

- **WHEN** a `feat`, `fix`, `refactor`, `docs` or `chore` commit declares no breaking change
- **THEN** it yields minor, patch, patch, none and none respectively
