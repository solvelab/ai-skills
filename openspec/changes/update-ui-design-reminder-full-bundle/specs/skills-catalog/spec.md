## MODIFIED Requirements

### Requirement: The UI design skill is recalled when a screen is written

The catalog SHALL ship a hook that fires before a file is written and, on the first write of a screen file in a
session, adds to the context a reminder to load the `ui-design` skill. The hook SHALL inform and SHALL NOT deny a
write. It SHALL remind at most once per session, counting a subagent as a context of its own, and SHALL stay silent
after the skill was loaded through the skill tool.

The skill SHALL count as available to the project when a plugin that ships it is enabled, `ai-skills-frontend` or
the full bundle `ai-skills`, or when its folder sits under `.claude/skills` of the project or of the user. Each
plugin SHALL be decided on its own, by the most local settings file that names it. The reminder SHALL name the
skill as the installation loads it, and `ai-skills-frontend:ui-design` when both plugins are enabled.

The hook SHALL be silent when the skill is not available to the project, when the file is not a screen, and when it is
a test, a story or generated output. It SHALL learn that the skill was loaded from the tool event and SHALL NOT read the
transcript. A malformed payload or an internal failure SHALL never cost the write. It SHALL carry a self-test that the
repository's CI runs as a blocking step, and SHALL declare what it does not cover.

#### Scenario: A feature request reaches a screen file without the skill

- **WHEN** a session in a project where the skill is available writes a component file and has not loaded the skill
- **THEN** the write goes through and the context receives one reminder naming the skill and the file

#### Scenario: The skill is already loaded

- **WHEN** the skill was loaded through the skill tool earlier in the session and a screen file is written
- **THEN** the hook produces no output

#### Scenario: The second screen of the session

- **WHEN** the reminder was already given and another screen file is written
- **THEN** the hook produces no output

#### Scenario: The skill is not available

- **WHEN** a screen file is written in a project that does not enable the skill
- **THEN** the hook produces no output

#### Scenario: Only the full bundle is enabled

- **WHEN** a screen file is written in a project where `ai-skills` is enabled and `ai-skills-frontend` is not
- **THEN** the context receives one reminder naming `ai-skills:ui-design`

#### Scenario: Both plugins are enabled

- **WHEN** a screen file is written with `ai-skills-frontend` and `ai-skills` enabled
- **THEN** the context receives one reminder, naming `ai-skills-frontend:ui-design`

#### Scenario: One plugin is turned off in the project

- **WHEN** the project's settings turn one of the two plugins off and the other is enabled
- **THEN** the reminder names the skill of the enabled one
- **AND** with the other one not enabled anywhere and no skill folder, the hook produces no output

