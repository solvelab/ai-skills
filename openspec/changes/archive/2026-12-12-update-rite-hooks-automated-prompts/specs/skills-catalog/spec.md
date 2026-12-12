## ADDED Requirements

### Requirement: Rite reminders ignore prompts the harness wrote

The hooks that inject the backlog rite and the grounding rite SHALL stay silent on a prompt that opens with a
background-task notice or with a subagent's report. A prompt that only quotes such a message, and a message relayed
from another session of the same person, SHALL be judged by its words as any other prompt.

#### Scenario: A background-task notice is silent

- **WHEN** the prompt opens with a task notice whose summary contains words that would trigger the reminder
- **THEN** neither hook writes anything

#### Scenario: A subagent's report is silent

- **WHEN** the prompt opens with the report a subagent hands back
- **THEN** neither hook writes anything

#### Scenario: A human request that quotes a notice still fires

- **WHEN** a person asks for a change and pastes a task notice after the request
- **THEN** the reminder is injected

#### Scenario: A message from another session still fires

- **WHEN** a message relayed from another session asks for a code change
- **THEN** the backlog reminder is injected
