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

### Requirement: Sprite sheet animation has a canonical home

The catalog SHALL carry one skill that governs the reproduction of ready-made frame-sheet art:
reading the sheet, normalising scale between pose groups drawn at different zooms, the single
cell shared by every pose, the frame rate, and the computation that keeps a walking figure's feet
from sliding. That skill is `sprite-animation`.

Every rule it publishes SHALL carry the defect that produced it, measured, and every number SHALL
be published as the formula that derives it rather than as a constant, because stride length,
travel distance and figure height differ per project. This is the catalog's general rule
*Prescribed numbers carry the rule that produces them* applied to this subject.

The skill SHALL state its boundary against `svg-animation` in both directions: `svg-animation`
owns understanding an object before drawing it and choosing the technology when no art exists;
`sprite-animation` owns replaying art that already exists as numbered frames. Neither reproduces
the other's mechanisms.

The height check of the cut SHALL compare sheets of the same posture for scale, and SHALL fail a seated or crouched
figure that is as tall as the standing one.

#### Scenario: A walking figure's feet slide and nothing fails

- **WHEN** an agent animates a walk cycle by picking a cycle duration and a travel duration
  independently
- **THEN** the skill supplies the computation that binds them —
  `speed = 2 × stride × fps ÷ frames_per_cycle` and `duration = distance ÷ speed` — so the defect
  is prevented rather than discovered on screen, since no test, typecheck or lint fails when the
  feet slide

#### Scenario: Pose groups drawn at different zooms are matched by an invalid proxy

- **WHEN** an agent tries to match the scale of a side-view pose group against a front-view group
  by measuring hair width, face width or any other single feature
- **THEN** the skill states that no such proxy is valid across viewing angles, and prescribes
  comparing the same figure side by side at candidate scales, aligned at the feet

#### Scenario: The walking direction is inferred from the drawing

- **WHEN** a sheet contains several pose groups and an agent decides which way a figure faces by
  looking at the frames
- **THEN** the skill requires one sheet per direction with the direction in the file name, so the
  question of which way the figure faces is not open to interpretation

#### Scenario: The frame rate does not divide the compositor rate

- **WHEN** a sprite animation is given a frame rate that does not divide 60
- **THEN** the skill states that one frame lasts two compositor updates and the next lasts three,
  and restricts the rate to divisors of 60

#### Scenario: The catalog gains a skill and its composition is updated with it

- **WHEN** `sprite-animation` is added to `skills/`
- **THEN** the README skill table and count, `generate.sh`, the embedding plugin and the
  `claude/skills/` mirror are updated in the same change, so `npx skills add <repo> --list` finds
  it with no orphan and no stale count

#### Scenario: A seated figure as tall as the standing one

- **WHEN** the height check runs on a standing group and a seated group of the same character, both of one median height
- **THEN** it fails, and it passes a seated group clearly shorter than the standing one

### Requirement: Tooling skills show what the tool prints today

Example output in a skill that ships a script SHALL be what that script prints for the example input, and a field a
skill documents SHALL carry the meaning the vendor documents for it. A script that runs in the background of the user's
session SHALL NOT take a lock the user's own commands need.

#### Scenario: Status line example

- **WHEN** the example input of `claude-statusline` is piped to the shipped script
- **THEN** the output is the one the skill shows

#### Scenario: Shell without EPOCHSECONDS

- **WHEN** the shipped status line runs on a bash that has no `EPOCHSECONDS`
- **THEN** its git cache still expires

#### Scenario: A default that varies

- **WHEN** a skill depends on a browser setting whose default changed between measurements
- **THEN** it tells the reader to set the value and does not state a default

#### Scenario: The status line takes no index lock

- **WHEN** the shipped status line runs in a repository with stat-dirty files
- **THEN** no `.git/index.lock` is created

#### Scenario: Status line empty case

- **WHEN** the empty-case command of `claude-statusline` is run as written
- **THEN** the output is the two lines the skill shows
