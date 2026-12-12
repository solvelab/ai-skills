## ADDED Requirements

### Requirement: R3F examples run on the versions they declare

An example published by an `r3f-*` skill that is not marked as an excerpt SHALL mount without an uncaught error on the
versions the skill declares, once given the imports and sibling names it leaves out. The skill SHALL state what was
added before verifying, and SHALL name any example that runs but fails the type check.

#### Scenario: A corrected example mounts

- **WHEN** a corrected block is completed with its imports and siblings and mounted in a browser
- **THEN** no component throws

#### Scenario: The verification claim names what was completed

- **WHEN** a reader opens the "Verified against" note of an `r3f-*` skill
- **THEN** it says that imports and sibling names were added before the type check, and lists the known exception where
  there is one

#### Scenario: A removed API does not appear as current

- **WHEN** an example uses an API of `three`, `zustand`, `@react-three/drei` or `@react-three/rapier`
- **THEN** that API exists in the declared version, and an older name appears only as a note for older versions
