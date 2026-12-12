## ADDED Requirements

### Requirement: The credential scan recognises NKEY seeds

The credential scanner SHALL report an NKEY seed of every type (user, account, operator, server, cluster, curve) as a
credential. The checksum the seed carries SHALL decide whether it is real, and the placeholder word filter SHALL NOT
silence this class, because a placeholder word can occur by chance in base32 text.

#### Scenario: A seed of any type

- **WHEN** a file the scanner reads carries a seed of one of the six types
- **THEN** the scan fails and names the file and the line, and its output does not contain the seed

#### Scenario: A public key

- **WHEN** a file carries an NKEY public key
- **THEN** the scanner reports nothing for it

#### Scenario: A made-up seed

- **WHEN** a script or a page shows the shape with a text whose checksum does not hold, such as `SU` and 56 `A`
- **THEN** the scanner reports nothing for it

#### Scenario: A real seed that spells a placeholder word

- **WHEN** a valid seed contains `TEST`, `FAKE` or `XXX`
- **THEN** it is still reported
