## ADDED Requirements

### Requirement: English practice beside the chat has a canonical home

The catalog SHALL contain one skill, `english-coach`, that governs short English practice in a card drawn by
its plugin above the prompt, for a learner who works in another language. The question, the answer and the
verdict SHALL NOT enter the conversation: the model never receives them, and the reply, the prompt and every
persisted artifact carry nothing of the practice.

Each card SHALL teach one chunk tied to its meaning, start a new item by recognition before production, and
use only words already taught plus the new one; the items that open together at the start MAY offer each
other's words as options. Every answer asked of the learner SHALL be in English, by a press where the question
has options, and by typing in any case. The level the learner states SHALL be a ceiling: a placement test may
confirm or lower it, never raise it. Answering SHALL be optional: skipping SHALL never count against the
learner, and the work SHALL go on with the card unanswered.

A deterministic script SHALL pick the item, write the question and grade the answer. What is persisted SHALL
be limited to the item, the step, the result, the level, the pause and the date, never what the learner typed.
A failure of the script SHALL never stop the work. The skill SHALL carry no number about how much it teaches.

#### Scenario: A new item starts by recognition

- **WHEN** a learner at level zero meets an item for the first time
- **THEN** the card shows the chunk with its meaning and asks for the English of it, or of one part of it, among
  English options, with no word that was not taught before or that does not open with it

#### Scenario: The learner says zero

- **WHEN** the learner answers the level question with zero
- **THEN** the practice starts at the first items, with no test

#### Scenario: An answer moves the item

- **WHEN** the learner answers the question on the card
- **THEN** a right answer moves the item one step forward, and a wrong one shows the model sentence and brings the
  item back, in later sessions too

#### Scenario: The conversation stays clean

- **WHEN** the learner answers, skips or changes the level on the card
- **THEN** no text of the practice reaches the model, and no turn starts

#### Scenario: The card is skipped

- **WHEN** the learner skips the card
- **THEN** it leaves the screen, nothing is recorded as wrong, and another question comes with the next request

#### Scenario: Nobody is watching

- **WHEN** the session is unattended
- **THEN** the plugin asks nothing and records nothing

### Requirement: A plugin group may carry its own hooks

A plugin group SHALL be able to publish hooks, declared in `plugin-hooks/<group>/hooks.json` and copied by the
generator, with the files beside it, into that group's tree. A hook SHALL run a script that a skill of the same group ships, addressed
through the plugin root, and SHALL NOT point into the maintainer's work tree. The generator SHALL refuse a
declaration for a group the tree does not yield, before any file is written.

A group that carries hooks SHALL be one whose purpose needs them, so that installing a group for its skills
never adds behaviour the user did not ask for. The README SHALL say which groups carry hooks.

#### Scenario: The group is published with its hooks

- **WHEN** the generator runs and a group declares hooks
- **THEN** the declaration and the files beside it are under that group's `hooks/` directory, and a second run leaves no diff

#### Scenario: Hooks for a group that does not exist

- **WHEN** a declaration names a group that no skill yields
- **THEN** the generator exits non-zero naming it, with the tree untouched

#### Scenario: The plugin is switched off in one project

- **WHEN** the plugin is enabled for the user and disabled in a project
- **THEN** its hooks do not run in that project
