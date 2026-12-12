## ADDED Requirements

### Requirement: The rite gate refuses an OpenSpec major it was not measured with

The repository's rite gate SHALL read the version of the `openspec` binary it is about to run and SHALL refuse one
outside the major version it was measured with, or one whose version it cannot read. The refusal SHALL name the
version found, the version supported and a command that runs the supported one. With no binary on the PATH the gate
SHALL keep running the version it pins. The `openspec` skill SHALL warn that `init` and `update` of the 2.x series
replace a skill directory of the same name.

#### Scenario: An unsupported major is refused by name

- **WHEN** the gate runs with an `openspec` on the PATH that reports `2.4.0`
- **THEN** it fails, names `2.4.0` and the supported version, prints the command that runs the supported one, and does
  not print that binary's validation output

#### Scenario: A supported binary behaves as before

- **WHEN** the gate runs with `openspec` 1.6.0 on the PATH, or with none
- **THEN** it validates every change and spec strictly and passes on a valid tree

#### Scenario: A failure under another supported version says so

- **WHEN** strict validation fails under a 1.x binary other than the pinned one
- **THEN** the gate names both versions and the command that repeats the validation with the pinned one

#### Scenario: The guard is itself gated

- **WHEN** the gate runs with `--selftest`
- **THEN** supported and unsupported version strings are judged and a wrong verdict fails the run, and the repository's
  CI runs that mode as a blocking step
