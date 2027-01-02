## ADDED Requirements

### Requirement: Native Codex installation
The installer SHALL install native skill links and render portable personal rules with the terse-response body for both Codex and all-tools installs. It SHALL preserve unrelated skills, back up replacements and avoid rewriting identical output.

#### Scenario: Install twice
- **WHEN** a user installs twice in a home with existing instructions
- **THEN** each source skill is linked under ~/.agents/skills and the original instructions are backed up once
- **AND** ~/.codex/AGENTS.md contains expanded rules without Claude-only hook instructions

#### Scenario: Update the catalog
- **WHEN** a merge or working tree index update changes the rules in the catalog clone
- **THEN** the installed sync command refreshes the instructions
- **AND** other repositories do not trigger the refresh

### Requirement: Optional attribution checks
The installer SHALL leave global Git configuration unchanged unless the user opts into global attribution checks.

#### Scenario: Enable global checks
- **WHEN** a user installs with --git-hooks
- **THEN** Git can initialize a repository and run local hooks
- **AND** the commit message check rejects prohibited signatures after local processing
