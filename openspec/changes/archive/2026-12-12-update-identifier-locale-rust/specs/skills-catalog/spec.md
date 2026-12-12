## MODIFIED Requirements

### Requirement: A shipped enforcement script declares what escapes it

A catalog skill that ships an executable check SHALL state, inside the check itself, the conditions
under which it does not fire, so that a passing run is not read as full coverage. The script SHALL
carry a self-test that injects one known defect per detection tier and fails when any goes
undetected, and any catalog-side wiring of that script SHALL be exercised by the catalog's own
validator self-test.

A check that skips a file because it cannot read its type SHALL count it as skipped in every input mode, the diff mode
included, so that zero findings is never printed over lines nobody read.

#### Scenario: A heuristic check states its blind spots

- **WHEN** a check relies on a curated word list, a morphology rule or a language it can tokenize
- **THEN** the words, patterns and file types that escape it are enumerated in the check
- **AND** the material outside its reach is identified as review-only rather than assumed compliant

#### Scenario: A precision failure is cheap to waive, not a blocked pipeline

- **WHEN** the check reports a finding the author judges correct as written
- **THEN** the finding names the file, the line and the token, and prints the exact waiver line to add
- **AND** the waiver requires a stated reason, so every exception is visible in review

#### Scenario: The shipped script is proven to run by the catalog that ships it

- **WHEN** the catalog documents that target repositories should wire the script into their own CI
- **THEN** the catalog's own CI executes that same script rather than a reimplementation of it, so
  the instruction is backed by a run and not by an assertion

#### Scenario: A diff touches a file the check cannot read

- **WHEN** a diff adds a line to a file whose type has no language profile, such as a `.toml`
- **THEN** the check prints how many files it skipped for that reason, and the exit code does not change

#### Scenario: A Portuguese identifier in Rust

- **WHEN** `fn buscar_cliente() {}` in a `.rs` file reaches the identifier check as a file, as a diff or on stdin
- **THEN** it is reported as a gating finding, while Portuguese in a comment, a doc comment, a string or a raw string is
  not
