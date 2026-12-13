## ADDED Requirements

### Requirement: English practice in the chat has a canonical home

The catalog SHALL contain one skill, `english-coach`, that governs short English practice at the end of the
assistant's final reply, for a learner who works in another language. Each block SHALL teach one chunk tied
to its meaning, start a new item by recognition before production, and use only words already taught plus
the new one; the items that open together at the start MAY offer each other's words as options. Every answer
asked of the learner SHALL be in English. The level the learner states SHALL be a ceiling: a placement test
may confirm or lower it, never raise it. Answering SHALL be optional, and ignoring a block SHALL never count against the learner.

A deterministic script SHALL pick the item, write the block and grade the answer; the model SHALL NOT create
items or judge answers. What is persisted SHALL be limited to the item, the step, the result, the level and
the date, never the text of a prompt. A failure of the script SHALL never stop the work.

The block SHALL NOT appear in a security warning, in the confirmation of an irreversible action, in an
unattended session, in a subagent, or in any persisted artifact. The skill SHALL carry no number about how
much it teaches.

#### Scenario: A new item starts by recognition

- **WHEN** a learner at level zero meets an item for the first time
- **THEN** the block shows the chunk with its meaning and asks for the English of it, or of one part of it, among
  English options, with no word that was not taught before or that does not open with it

#### Scenario: The learner says zero

- **WHEN** the learner answers the level question with zero
- **THEN** the practice starts at the first items, with no test

#### Scenario: An answer moves the item

- **WHEN** the learner answers the pending question
- **THEN** a right answer moves the item one step forward, and a wrong one shows the model and brings the item
  back, in later sessions too

#### Scenario: An ordinary prompt is not an answer

- **WHEN** the next prompt is a request about the work and not an attempt at the pending question
- **THEN** nothing is recorded as wrong and the work goes on

#### Scenario: Nobody is watching

- **WHEN** the session is unattended, or the prompt is a background task notice or a subagent's report
- **THEN** the hook prints nothing

### Requirement: A plugin group may carry its own hooks

A plugin group SHALL be able to publish hooks, declared in `plugin-hooks/<group>/hooks.json` and copied by the
generator into that group's tree. A hook SHALL run a script that a skill of the same group ships, addressed
through the plugin root, and SHALL NOT point into the maintainer's work tree. The generator SHALL refuse a
declaration for a group the tree does not yield, before any file is written.

A group that carries hooks SHALL be one whose purpose needs them, so that installing a group for its skills
never adds behaviour the user did not ask for. The README SHALL say which groups carry hooks.

#### Scenario: The group is published with its hooks

- **WHEN** the generator runs and a group declares hooks
- **THEN** the declaration is under that group's `hooks/` directory, and a second run leaves no diff

#### Scenario: Hooks for a group that does not exist

- **WHEN** a declaration names a group that no skill yields
- **THEN** the generator exits non-zero naming it, with the tree untouched

#### Scenario: The plugin is switched off in one project

- **WHEN** the plugin is enabled for the user and disabled in a project
- **THEN** its hooks do not run in that project

## MODIFIED Requirements

### Requirement: Terse response has a canonical home

The catalog SHALL contain one skill that governs the **shape of the assistant's chat response**
when a maintainer asks for it terse: what is dropped (articles, filler, pleasantries, hedging,
narration of tool calls, decorative tables and emoji, long raw error dumps), what is never dropped
(negations and qualifiers that flip meaning, numbers and units, exact technical terms, code blocks,
error strings, the user's language), and what compression is not (invented abbreviations, arrows,
words added to sound terse, grammar mangled where the plain form costs the same).

The skill SHALL state when the terse register yields: security warnings, confirmations of an
irreversible action, multi-step sequences whose order would be misread, compression that creates
technical ambiguity, and a request to clarify. It SHALL state where it does not apply at all —
code, comments, commits, pull requests, issues, documentation, memory files and any message to a
third party are written in normal prose — and the phrase that turns it off for the session. It SHALL name
the block of `english-coach` as outside the register, in one line that links to that skill.

The skill SHALL carry a single register. Intensity levels, alternative scripts and any mechanism
that needs a hook, a flag file or a per-prompt tracker SHALL NOT be part of it: the always-on path
is the maintainer's own rules file, which links here.

The skill SHALL cite the upstream it was harvested from with a pin (commit, content hash, licence)
and SHALL carry no number about its own effect. The only measurement that exists for response
shape on the maintainer's model (`research/i-have-adhd/`) returned NO-CLAIM, and the skill's own
gate is non-regression against what it replaces, recorded in that directory, not a claim.

#### Scenario: A terse answer keeps what carries meaning

- **WHEN** the terse register is on and the answer contains a negation, a number, a code block or
  an error string
- **THEN** those survive verbatim while articles, filler and pleasantries are dropped

#### Scenario: A security warning is written plainly

- **WHEN** the response warns about a destructive or irreversible action
- **THEN** the warning is written in full, clear prose, and the terse register resumes only after it

#### Scenario: Persisted artifacts are never terse

- **WHEN** the assistant writes code, a commit message, a pull request, an issue, documentation or
  a memory file while the terse register is on
- **THEN** that artifact is written in normal prose, unchanged by the register

#### Scenario: The register turns off by phrase

- **WHEN** the user says the stop phrase
- **THEN** the assistant confirms in one line and answers in its default style for the rest of
  the session, with no flag file or hook involved

#### Scenario: The skill carries no effect number

- **WHEN** the skill or the catalog README describes what the terse register saves
- **THEN** no percentage or token figure appears, and the reader is pointed to the measurement
  directory and its verdict instead

#### Scenario: The English block survives the terse register

- **WHEN** the terse register is on and the `english-coach` hook hands a block for the reply
- **THEN** the block is copied whole at the end, and the rest of the reply stays terse and in the user's language
