## MODIFIED Requirements

### Requirement: Triggers live in the description, not the body

A skill SHALL NOT carry a `How to Use`, `When to use this skill`, `Trigger Test Cases`, `Prompt` or
`Usage` section in its `SKILL.md`. Such a section is read only after the skill has already been
selected, so it cannot influence routing, and it costs context on every invocation. Trigger and
anti-trigger information SHALL live in the frontmatter `description`, which is what the model reads
when choosing a skill.

The check SHALL recognise such a section by its level-two hash heading wherever the heading stands on a line of
its own indented by at most three spaces, with any spaces or tabs between the hashes and the text, and with or
without a closing run of hashes separated from the text. A line indented by four spaces is code and SHALL NOT be
reported, and neither SHALL a line of the frontmatter. The forms the check does not tell apart SHALL be named in the check itself.

Folding a trigger into the description SHALL respect the size limit fixed by *Uniform frontmatter
metadata*. When the description cannot hold everything, what stays is what routes: the quoted
phrases a user would say, the "Use when" conditions and the "Do NOT use for" boundary. What moves
out first is what does not route: sentences describing what the skill covers, file paths,
configuration detail and enumerations that the body or a reference already carries. The overflow
goes to the first paragraph of the body or to a file under `references/`, never to a body section
that restates triggers.

#### Scenario: A trigger case not present in the description is folded in, not filed away

- **WHEN** a skill's body lists a trigger or anti-trigger case that its description does not cover
- **THEN** the case is added to the description, where it can affect selection
- **AND** the body section is removed rather than kept as a duplicate

#### Scenario: Every skill states where it does not apply

- **WHEN** another skill in the catalog covers an adjacent area
- **THEN** the description names it, either as an explicit "Do NOT use for … (that is `<skill>`)"
  clause or as a redirect ("for X use `<skill>`"), so the two do not compete for the same prompt

#### Scenario: The fold does not push the description over the limit

- **WHEN** adding a trigger to a description would take it past 1024 parsed characters
- **THEN** non-routing content is moved out of the description first — to the body's first
  paragraph or to `references/` — and every quoted trigger phrase present before the edit is still
  present after it, recorded as a before/after table in the change that made the edit

#### Scenario: A body section that duplicates the description is removed, not folded

- **WHEN** a skill carries a body section whose trigger content already appears in its description
- **THEN** the section is removed and nothing is added to the description, because the fold exists
  to carry information into the description, not to repeat it

#### Scenario: A forbidden heading in another written form is reported

- **WHEN** a `SKILL.md` carries `Usage` as a level-two heading indented by one to three spaces, or with closing hashes
- **THEN** the check reports it exactly as it reports `## Usage`

#### Scenario: A line that is not that heading stays silent

- **WHEN** the same text is indented by four spaces, or its hashes are glued to the end of the word (`## Usage##`)
- **THEN** the check reports nothing about it

## ADDED Requirements

### Requirement: The skill check reports a file it cannot read

A Markdown file under `skills/` that cannot be read as UTF-8 text SHALL be one finding of the skill check, carrying
the path of the file and the reason, and SHALL NOT end the run. This covers a `SKILL.md`, a page under
`references/`, a page reached through a linked directory, a directory carrying the file suffix, a link to a file
that does not exist and a file whose name is not UTF-8. The other skills SHALL
still be checked by every check, the ones that run in a separate process included: a check that such a file silences
for the whole catalog reports a clean result nobody measured. When the check goes on over the text with replacement
characters, the finding SHALL be recorded regardless of what the other checks say.

#### Scenario: A skill that is not UTF-8 does not hide the others

- **WHEN** one `SKILL.md` carries a byte that is not UTF-8, a second skill carries a forbidden heading and a third one
  a Portuguese identifier in a code example
- **THEN** the check reports the first file by its path, reports the other two defects, and exits non-zero

#### Scenario: A reference page that is not UTF-8

- **WHEN** a page under `references/` carries a byte that is not UTF-8
- **THEN** the check reports that page once, by its path, and the other pages and skills are still checked

#### Scenario: A name that promises a page and is not one

- **WHEN** `references/` holds a directory named `x.md`, or a link to a file that does not exist
- **THEN** the check reports it by its path instead of ending the run

#### Scenario: A page behind a linked directory

- **WHEN** a skill, or its `references/`, is a link to a directory, and a page in it carries a byte that is not UTF-8
- **THEN** the check reports that page, instead of reading it and passing

#### Scenario: A name that is not UTF-8

- **WHEN** a readable page has a file name that is not UTF-8, and another skill carries a Portuguese identifier
- **THEN** the check reports the name and the identifier

#### Scenario: A page that links outside its skill

- **WHEN** a page under `references/` is a link to a file outside the skill
- **THEN** the run does not end, and the page is an orphan only when nothing in the skill cites it
