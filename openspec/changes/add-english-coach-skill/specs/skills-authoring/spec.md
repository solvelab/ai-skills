## MODIFIED Requirements

### Requirement: Single canonical home per rule

Every cross-cutting rule SHALL be defined in exactly one skill and referenced by link (with at most a
one-line summary) everywhere else. Canonical map: trust boundary → `fivem-lua`;
fallback/negative-cache/clamping → `backend-resilience`; REST negative-testing checklist →
`api-resilience-testing`; adversarial methodology → `bug-hunter`; OpenSpec lifecycle → `openspec`;
claim verification, the research ladder, not-found reporting and the off-script scope guard →
`verify-before-claiming`; the identifier/prose language boundary, the untranslatable-domain-term
exception and the identifier migration policy → `code-locale`; code volume — the reuse-before-writing
ladder, the root-cause rule for bug fixes, the never-simplified-away carve-outs, the `lean:` marker
with its ledger, and the over-engineering review lens → `lean-code`; test order — writing the failing
test before the code it covers, what makes such a test legitimate, and when the cycle does not apply
→ `tdd`; which artifact a cross-cutting rule becomes — skill, hook, CI script or agent — and when
dispatching a subagent pays for itself, including model/effort tiering, least-privilege `tools` and
the output contract → `agent-delegation`; the terse shape of a chat response — what is dropped,
what never is, when the register yields and where it does not apply — → `terse-response`;
reproducing ready-made frame-sheet art — reading the sheet, normalising scale between pose
groups, the single cell, the frame rate and the computation that keeps the feet from sliding
— → `sprite-animation`; the visual and textual quality of screens people work in — who uses them, plain
labels, the committed look, the accessibility floor and the proof by capture — → `ui-design`; short English
practice beside the chat — what a card asks, what stays out of the conversation and how progress is kept — →
`english-coach`.

#### Scenario: Orchestrator skill references instead of restating

- **WHEN** `openspec-drivezone` describes its Fallback and Bug-Hunter gates
- **THEN** each gate row links to the canonical skill with a one-line summary
- **AND** no mechanism list from a sibling skill is reproduced inline

#### Scenario: A stack-specific instance links to the general rule

- **WHEN** a skill states a domain instance of a rule that has a canonical home elsewhere — reading
  the CSP EmmyLua stub before calling an API, or reading the chart template before emitting a field
- **THEN** the instance keeps its stack-specific text and gains one sentence linking to the canonical
  skill for the general form, rather than reproducing the general rule inline

#### Scenario: Doctrine that acquires a canonical home stops being restated

- **WHEN** a rule previously stated in full inside one skill is given a canonical home
- **THEN** the original statement is reduced to a link with at most a one-line summary, so the
  catalog carries the doctrine exactly once

#### Scenario: A prose-language rule keeps its text and gains a scope clause

- **WHEN** a skill instructs the agent to match the repository's working language — issue text, docs
  prose, commit subjects, issue headings
- **THEN** the instruction is preserved unchanged and gains one clause stating that it governs prose
  only, plus a link to the canonical skill for the machine layer
- **AND** the machine-layer rule is not reproduced inline in that skill

#### Scenario: A dependency-restraint instance links to the general rung

- **WHEN** a skill states a stack-specific instance of "no new dependency for what a few lines do" —
  a stdlib-only rule for a bare container, a no-new-supply-chain rule for a sidecar
- **THEN** the instance keeps its text and gains one line linking to `lean-code` for the general
  rung of the ladder, rather than reproducing the ladder inline

#### Scenario: Two skills that touch the same subject at different times

- **WHEN** one skill governs what is written before a change and another governs what is done to it
  afterwards
- **THEN** each names the other and the boundary between them, so neither restates the other's rule
- **AND** the canonical map carries one entry per rule, not one per subject

#### Scenario: A rule that lives outside the catalog is given a home inside it

- **WHEN** a cross-cutting rule is stated only outside `skills/` — in the maintainer's personal
  rules, in a comment inside a shipped hook, or in an archived change
- **THEN** the rule is moved into the skill the canonical map names for it, and each outside
  location is reduced to a link with at most a one-line summary
- **AND** a location that is published as an example rather than as a contract is reduced the same
  way, because two published statements of one rule are two sources that can diverge

#### Scenario: A response-shape rule lives in its skill, not in a plugin hook

- **WHEN** the maintainer's rules file carries an always-on terse block
- **THEN** the block is a few lines that link to `terse-response`, and the doctrine — what is
  dropped, what never is, when the register yields — is stated only in that skill

#### Scenario: Drawing an object and replaying a sheet are different homes

- **WHEN** a request asks for a figure to move and the art already exists as numbered frames
- **THEN** the frame-sheet rules are read from `sprite-animation`, and `svg-animation` is consulted
  only for what it owns — understanding the object before drawing it, and choosing the technology
  when there is no art yet — so neither skill restates the other

### Requirement: English as catalog locale

All skill content SHALL be written in English. This requirement governs the **documentation prose of
this catalog** — the text of `SKILL.md` and `references/` files. The natural language of the code a
skill teaches, shows in an example, or produces in a target repository is governed separately by the
identifier/prose language boundary whose canonical home is `code-locale`, and the two SHALL NOT be
conflated: a catalog written in English can still teach an agent to emit identifiers in another
language, which is the defect that separating them prevents.

Data a skill ships for a person who reads another language — a deck of phrases with their translation, the
text shown to that learner — is neither documentation prose nor an identifier: its values MAY be in that
person's language, while its keys and the prose around it stay in English.

#### Scenario: Project-specific skill is still English

- **WHEN** a skill documents a project-specific workflow (e.g. `openspec-drivezone`)
- **THEN** its content is in English regardless of the project's working language

#### Scenario: Catalog locale is not read as a rule about produced code

- **WHEN** an author asks whether this requirement already covers the identifiers, route segments or
  schema names appearing in a skill's code examples
- **THEN** the requirement states that it does not, and names `code-locale` as the rule that does,
  so the absence of an identifier rule cannot be mistaken for coverage

#### Scenario: Learner-facing data keeps the learner's language

- **WHEN** a skill ships a deck whose values are Portuguese sentences and their English counterparts
- **THEN** the values stay as they are, and the keys, the script and the skill's prose are in English
