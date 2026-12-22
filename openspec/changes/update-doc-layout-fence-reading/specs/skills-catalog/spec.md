## MODIFIED Requirements

### Requirement: Project documentation layout has a canonical home

The catalog's documentation skill SHALL decide not only **which** documents a project gets, but
what each one is **called**, what **facts live inside it**, and in which **languages** it exists.
The decision SHALL be published as a closed map — one slot per reader need, one canonical name per
slot, written in English — instead of a set of conditions that lets two projects earning the same
right spell it differently.

A slot a project does not earn SHALL NOT become an empty document. It SHALL be declared absent, with
its reason, in the README's documentation index, so a reader can tell a decision from an omission.

Every legacy name the map absorbs SHALL be listed with the canonical name it migrates to, and the
list SHALL be drawn from names measured in real repositories rather than invented for the table.

The skill SHALL publish an ownership rule: each kind of fact — environment variables, endpoints,
operational resources, requirements, decisions, development commands, troubleshooting — has exactly
one owning document and one fixed shape there, and every other document links instead of repeating
it. The fixed shape SHALL be what makes ownership detectable, and the skill SHALL state what that
detection cannot see.

Requirements SHALL have a cumulative home of their own, independent of whether the repository runs a
spec-driven workflow. Where such a workflow exists, that document SHALL index and link its
capabilities rather than restate them.

Where a project documents in two languages, the skill SHALL name one language as the source and the
other as a mirror written in the same commit, with identical code blocks and matching section
numbering. Parity SHALL be checked as structure, never as freshness of translation.

The skill SHALL ship a checker that audits the **repository layout** — canonical slot present or
declared, legacy name with its destination, loose documents at the root, dated reports outside their
directory, file names written in another language, mirror parity, and fact ownership — beside the
existing checker that audits a single page. The layout checker SHALL prove every rule with an
injected defect in its own self-test, SHALL never move a file, and SHALL declare in its own docstring
what it cannot judge.

A layout rule SHALL NOT ship as a gate until its false-positive rate has been measured on real
repositories; a rule whose noise exceeds what the catalog already rejected for a page rule SHALL ship
review-only, with the measurement recorded.

The README SHALL carry a closed list of contents: the one-sentence what and why, install and the
quick start, the shortest usage example, the `## Documentation` index, the development-commands table
the ownership rule already gives it, and links to contributing and the license. Every other kind of
content found in READMEs SHALL be named with the document that owns it, or named as belonging in no
document. The README and its mirror SHALL stay within a line budget of 200 lines, kept as one named
constant in the page checker, with its measured source recorded in one reference of the skill. The
page checker SHALL report a README over the budget as a finding that names its longest sections and,
where the map gives one, the document each belongs to; a README within the budget SHALL produce no
such finding. Shortening a mandatory part of the list to meet the budget SHALL be stated as a defect.

A page SHALL be able to meet every rule the skill publishes at once. A `README.md` and its mirrors SHALL owe no page
index, whatever their length, because their contents are already a closed list; the skill SHALL name the other pages
that owe none, the one-shot records. The page checker SHALL accept the field names of an option entry in English and in
the project's language (Portuguese), with the same order rule. The templates SHALL identify each owned table where the
skeleton that carries it is, and a worked example SHALL NOT list in its index a section it omits without saying so.

The page checker SHALL read a page as GitHub renders it. A fenced block SHALL end only at a fence of the same kind and
at least the same length, or with the quote or list item that holds it; indented code, a block HTML comment and front
matter SHALL NOT be judged as text. Headings, tables and alerts SHALL be recognized in the forms GitHub renders,
inside a quote included, and an index link SHALL be matched to its section by the anchor GitHub generates, whatever
the form of the link. A form the checker does not read, or a case it cannot judge, SHALL be named in its docstring
with the reason. The report on a long parent section SHALL be printed and SHALL NOT fail the run by itself. No input
SHALL stop the checker with a traceback.

The two checkers SHALL answer the same page the same way about fenced blocks: the layout checker SHALL take where each
block starts and ends from the reading of the page checker, for every rule that depends on it, and SHALL carry no
reading of its own. When the page checker is not in the same folder, or is a version that does not give that reading,
the layout checker SHALL name the file it needs on stderr and end with exit code 2, never with a verdict. Both
self-tests SHALL run in the repository's CI.

#### Scenario: A README over the budget names where its sections go

- **WHEN** the page checker runs on a `README.md` of 201 lines whose longest section is `## Configuration`
- **THEN** it reports the README over the budget of 200 lines, naming that section with its size and
  `docs/en/SETUP.md` as its owner

#### Scenario: A README within the budget is silent

- **WHEN** the page checker runs on a `README.md` of exactly 200 lines
- **THEN** it reports no budget finding

#### Scenario: The mirror owes the same budget

- **WHEN** the page checker runs on a `README.pt-BR.md` over 200 lines
- **THEN** it reports the same finding, with owners in the `docs/pt-BR/` tree

#### Scenario: Two projects earning the same document spell it the same way

- **WHEN** two repositories both earn the architecture document
- **THEN** both write `docs/en/ARCHITECTURE.md`, and a repository carrying the legacy name is
  reported with that canonical name as its destination

#### Scenario: A slot the project does not earn is declared, not created

- **WHEN** a project has a single deploy target and earns no operations document
- **THEN** no such file is created, and the README's documentation index carries the slot with
  `not applicable` and the reason

#### Scenario: A fact lives in exactly one document

- **WHEN** the environment-variable table is written in the setup document
- **THEN** no other document repeats that table, and the checker reports the canonical header row
  found outside the owning document

#### Scenario: The mirror is checked as structure, not as translation

- **WHEN** the English source and its mirror carry the same sections in the same order with the same
  code blocks, while a paragraph of the mirror reads as an older wording
- **THEN** the parity check is silent, and the skill states that freshness of translation is
  review-only with the reason it was not made a gate

#### Scenario: Requirements exist without a spec-driven workflow

- **WHEN** a repository has no `openspec/` directory
- **THEN** the requirements document still exists with purpose, users, numbered functional and
  non-functional requirements and a glossary

#### Scenario: Requirements point at the specs instead of copying them

- **WHEN** a repository runs a spec-driven workflow
- **THEN** the requirements document indexes the capabilities and links each specification, and
  restates none of them

#### Scenario: A layout rule ships only with its measured noise

- **WHEN** a layout rule reproves correct documents on the repositories it was measured against, at
  a rate above the one that already sent a page rule to review-only
- **THEN** the rule ships review-only with the count recorded, rather than as a gate

#### Scenario: A README over 100 lines carries no index

- **WHEN** the page checker runs on a `README.md`, or a mirror of it, of more than 100 lines with no index
- **THEN** it reports no index finding, and it still reports one for another document of that length

#### Scenario: Field names in either language

- **WHEN** an option entry carries its facts line as `**Type** … **Default** …`, or as `**Tipo** … **Padrão** …`
- **THEN** the page checker accepts it, and reports the same entry with the two fields swapped

#### Scenario: A fence inside a longer fence stays an example

- **WHEN** a page shows a block fenced with four backticks that holds a three-backtick fence and an unknown alert type
- **THEN** the page checker reports nothing about that alert, and still reports one written after the block

#### Scenario: A table without outer pipes is measured

- **WHEN** a table written without outer pipes, or inside a quote, has a cell whose visible text is over 120 characters
- **THEN** the page checker reports the cell, and reports nothing for a line between pipes with no delimiter row

#### Scenario: A repeated heading has its own anchor

- **WHEN** a page over 100 lines has two `## Setup` sections and an index that links only `#setup`
- **THEN** the page checker reports the second section as missing, and accepts it once the index links `#setup-1`

#### Scenario: A long section alone does not fail the run

- **WHEN** the only finding of a run is the report on a long parent section
- **THEN** the finding is printed and the exit code is 0

#### Scenario: An option entry that omits a field

- **WHEN** an option entry carries only some of the fields, in the published order
- **THEN** the page checker accepts it, and its docstring says why it cannot tell an omitted field from a forgotten one

#### Scenario: A folder named like a page

- **WHEN** the page checker runs on a directory holding a folder whose name ends in `.md`, or a file that is not UTF-8
- **THEN** it reads the pages it finds and ends with its summary line, without a traceback

#### Scenario: A mirror that misses a section after a nested example

- **WHEN** a source page and its mirror both show a block fenced with four backticks that holds a three-backtick line, and
  the mirror misses a section written after it
- **THEN** the layout checker reports the number of sections, and no code block that differs

#### Scenario: A nested example that differs in the mirror

- **WHEN** the only difference between a page and its mirror is a line inside a block that holds a shorter fence
- **THEN** the layout checker reports one code block that differs

#### Scenario: A fence that opens on the line of a list item

- **WHEN** a page and its mirror have a fence opened on the line of a list item, and the mirror misses a later section
- **THEN** the layout checker reports the number of sections

#### Scenario: The layout checker was copied alone

- **WHEN** the layout checker runs in a folder without the page checker, or beside a version of it from before this
  reading existed
- **THEN** it names the missing file or version on stderr and ends with exit code 2, printing no finding
