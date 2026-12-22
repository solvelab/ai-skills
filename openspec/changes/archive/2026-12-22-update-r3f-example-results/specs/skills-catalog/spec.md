## MODIFIED Requirements

### Requirement: R3F examples run on the versions they declare

An example published by an `r3f-*` skill that is not marked as an excerpt SHALL mount without an uncaught error on the
versions the skill declares, once given the imports and sibling names it leaves out. The skill SHALL state what was
added before verifying, and SHALL name any example that runs but fails the type check. An example or a performance
statement of an `r3f-*` skill SHALL also give the result it states: the timing, the motion, the physics, the pixels and
the effect named in its text or comments.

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

#### Scenario: A copied example gives the result it states

- **WHEN** an example states a period, a rate, a constant force, a screen-space value or an effect of an API call
- **THEN** running it on the declared versions gives that result
