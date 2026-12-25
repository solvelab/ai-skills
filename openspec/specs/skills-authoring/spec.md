# skills-authoring Specification

## Purpose

Conventions governing how every skill in this catalog is written, for human contributors and AI
agents alike: uniform frontmatter metadata, English as the catalog locale, a single canonical home
for each cross-cutting rule (siblings link instead of restating), and empirically verified claims
about external tool behavior. CI and the skills-rite Quality Gates enforce these requirements on
every change that touches `skills/`.
## Requirements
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
labels, the committed look, the accessibility floor and the proof by capture — → `ui-design`.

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

### Requirement: Uniform frontmatter metadata

Every `skills/<name>/SKILL.md` SHALL carry: `name` (== directory), `description` (folded block scalar),
`metadata.author: solvelab`, `metadata.version` (semver), `metadata.category` from the controlled set
{backend, testing, fivem, game, assettoserver, devops, docs, git, process, nui, frontend,
tooling}, `license: MIT`,
and `compatibility`.

The controlled set is the one the CI frontmatter check enforces. When the two disagree, the gate is
authoritative and this document is corrected, because a contributor who follows a document that is
behind its gate writes a change the build rejects.

All seven SHALL be enforced by that check, each with a file-specific error naming the field. Where a
value is fixed by this requirement — `metadata.author: solvelab`, `license: MIT`, and the folded
`description` — the check SHALL assert the **value**, not merely the presence of the key, because a
key present with the wrong value satisfies a presence check while violating the requirement.

The catalog declares itself an implementation of the open Agent Skills standard
(agentskills.io/specification), so the size limits that standard fixes SHALL hold for every skill:
`description` is at most 1024 characters and `compatibility` at most 500. Both limits are measured
on the **YAML-parsed value** — the string a consumer receives after the folded scalar is unfolded —
counted in characters (code points), never on the raw frontmatter block and never in bytes. The raw
block carries the indentation and line breaks of the folded scalar and measures more than the
value — 6–26 characters more across this catalog, 1024 raw against 998 parsed on one skill — so a
gate on the raw block would reject a skill the standard accepts.

#### Scenario: CI rejects incomplete frontmatter

- **WHEN** a skill is added or edited without `name` matching its directory, without `description`,
  `metadata.author`, `metadata.version`, `license` or `compatibility`, with a category outside the
  controlled set, with `metadata.author` or `license` set to anything other than the value fixed
  above, or with a `description` that is not a folded block scalar
- **THEN** the CI validate job fails with a file-specific error naming the field

#### Scenario: The documented set matches the enforced set

- **WHEN** a category is added to the CI frontmatter check
- **THEN** this requirement is updated in the same change, so no contributor reads a controlled set
  that is narrower than the one the build accepts

#### Scenario: A field the document mandates is not left to review alone

- **WHEN** this requirement names a field that the frontmatter check does not verify
- **THEN** either the check is extended to cover it, or the field is identified as review-only, so
  that the gap between the document and the gate is never silent

#### Scenario: A description over the limit fails the build with its measured size

- **WHEN** a skill's parsed `description` exceeds 1024 characters, or its parsed `compatibility`
  exceeds 500
- **THEN** the catalog validator fails naming the skill, the check and the measured size next to the
  limit, so the author knows how much has to move out of the frontmatter

#### Scenario: The limit is measured the way the standard measures it

- **WHEN** a `description` measures 1024 characters on the raw frontmatter block and 998 once parsed
- **THEN** the skill passes, because the limit applies to the parsed value — the same value the
  standard's reference validator measures — and not to the block as written in the file

### Requirement: English as catalog locale

All skill content SHALL be written in English. This requirement governs the **documentation prose of
this catalog** — the text of `SKILL.md` and `references/` files. The natural language of the code a
skill teaches, shows in an example, or produces in a target repository is governed separately by the
identifier/prose language boundary whose canonical home is `code-locale`, and the two SHALL NOT be
conflated: a catalog written in English can still teach an agent to emit identifiers in another
language, which is the defect that separating them prevents.

#### Scenario: Project-specific skill is still English

- **WHEN** a skill documents a project-specific workflow (e.g. `openspec-drivezone`)
- **THEN** its content is in English regardless of the project's working language

#### Scenario: Catalog locale is not read as a rule about produced code

- **WHEN** an author asks whether this requirement already covers the identifiers, route segments or
  schema names appearing in a skill's code examples
- **THEN** the requirement states that it does not, and names `code-locale` as the rule that does,
  so the absence of an identifier rule cannot be mistaken for coverage

### Requirement: Verified enforcement claims

Any claim a skill makes about external tool behavior (CLI validation, runtime checks, generated
output) SHALL be empirically verified before publication, and every enforcement mechanism the skill
describes SHALL state where enforcement actually happens (tool-level, script, CI, or convention-only).

#### Scenario: Tool-behavior claim is probe-tested

- **WHEN** a skill states that a tool blocks, validates, or refuses an input
- **THEN** the claim is backed by a reproducible probe against the tool version in use, and the skill
  names the enforcing layer explicitly

#### Scenario: Advisory mechanisms are not sold as hard gates

- **WHEN** a mechanism only guides generation or relies on convention (e.g. schema templates feeding
  artifact scaffolding)
- **THEN** the skill labels it advisory and points to the structural gate (script/CI) that makes it
  mandatory, or states that none exists

### Requirement: Prescribed numbers carry the rule that produces them

A skill that prescribes numeric configuration SHALL publish the rule, formula or computation the
target system uses, so an adopter can derive and audit the values instead of copying them. A
configuration snapshot taken from a running deployment SHALL NOT be presented as a validated
baseline unless it has been re-derived from that rule; "it works in production" is not derivation,
because a defect that only manifests beyond the conditions reached in production looks identical to
a correct value.

Where the target system can compute the value itself, the skill SHALL say so and SHALL prefer that
over hardcoded constants.

A prescribed block SHALL NOT mix settings from different domains under one heading when the system's
own schema groups them together; a setting whose effect lies outside the section's subject SHALL be
called out separately, with the effect named.

#### Scenario: Baseline copied from a deployment

- **WHEN** a skill documents configuration values observed on a working production system
- **THEN** each value is either derived from the published rule or marked as an unverified
  observation, and values that only hold for that deployment's scale are labelled with the
  conditions they were verified under

#### Scenario: The system can derive the value itself

- **WHEN** the target system computes a sane default when a setting is left empty or zero
- **THEN** the skill recommends that default and shows the computation, rather than prescribing a
  constant that silently diverges as the surrounding configuration changes

#### Scenario: A setting is filed under a misleading heading

- **WHEN** the system's schema groups a setting with unrelated ones (for example, an access limit
  nested under a performance-tuning block)
- **THEN** the skill documents its real effect separately from the block, so a reader tuning that
  block does not carry the setting along by copy-paste

### Requirement: Simulated failure behaviour

Any claim a skill makes about how prescribed code behaves under failure (timeout, dependency down,
partial payload, concurrency, replay, hostile input) SHALL be backed by a reproducible run of that
code against that failure before publication, and the skill SHALL state the measured outcome where it
motivates a rule.

A claim about a **performance or concurrency property** — blocking, serialization, throughput — SHALL
likewise be measured rather than asserted, and the measurement's conditions stated, so a reader can
reproduce or refute it.

#### Scenario: Prescribed snippet is exercised against the failure it claims to handle

- **WHEN** a skill ships a code snippet as the recommended handling for a failure mode
- **THEN** the snippet is run against that failure mode and the observed result is recorded
- **AND** if the result contradicts the surrounding doctrine, the snippet is corrected before the
  skill is published

#### Scenario: A quantified claim carries its measurement

- **WHEN** a rule is justified by a cost, a count, or a latency (e.g. "N callers each pay the full
  timeout", "worst case is X seconds")
- **THEN** the skill states the measured number and the conditions it was measured under, rather than
  an unquantified assertion

#### Scenario: A concurrency claim is demonstrated, not asserted

- **WHEN** a rule rests on a property like "this blocks the event loop" or "these serialize"
- **THEN** the property is demonstrated with a runnable measurement and the skill records the numbers
  and the conditions, instead of relying on the reader trusting the mechanism

### Requirement: Description agrees with body

A skill's frontmatter `description` SHALL NOT state a policy that its body contradicts. The
description is loaded into every session and drives skill selection, so a conflict there is resolved
by the model, not by the author.

#### Scenario: Conflicting policy is caught before publication

- **WHEN** a skill's description asserts a behaviour ("always creates X", "never does Y") that a rule
  in the body qualifies or reverses
- **THEN** the conflict is resolved to a single policy and stated once, in the body, with the
  description summarizing it rather than restating a stronger claim

#### Scenario: Behavioural promises are attributed to the governing rule

- **WHEN** a skill's output set depends on a condition (a decision table, a detected file, a user
  request)
- **THEN** the description names the condition rather than promising an unconditional result

### Requirement: Code blocks compile or are marked

A fenced code block tagged with a compiled or type-checked language SHALL either be a module that compiles against the
skill's stated stack, or carry an explicit marker identifying it as an illustrative excerpt. A block SHALL be tagged
with the language it actually contains. A block MAY leave out an import or a name defined in a neighbouring block only
when the omission is listed in the table its compile check reads; a name that is neither declared nor listed is a
defect.

#### Scenario: Excerpt is distinguishable from broken code

- **WHEN** a skill shows a fragment that is not a complete module (a bare JSX element, a partial
  function body)
- **THEN** the block carries an excerpt marker, so a reader and a compile check can both tell it apart
  from a block that is simply wrong

#### Scenario: Compilable block is verified by compiling it

- **WHEN** a skill ships a block presented as usable code in a compiled language
- **THEN** it is extracted and compiled against the declared dependency versions before publication,
  and unresolved imports or type errors are fixed rather than shipped

#### Scenario: A TSX block that uses an absent API fails the pipeline

- **WHEN** a `tsx` block without the excerpt marker uses an export, property or prop the pinned version does not have
- **THEN** the pipeline fails and names the Markdown file and the line

#### Scenario: A concession nobody needs fails the pipeline

- **WHEN** the table lists an import, a neighbouring name, an element or an expected error that no block needs any more
- **THEN** the pipeline fails and names the entry to remove

#### Scenario: The declared version is the compiled version

- **WHEN** a skill with `tsx` blocks states a package version other than the one the check compiles against
- **THEN** the pipeline fails and names both versions

#### Scenario: A check that could not run is not a pass

- **WHEN** the dependencies are missing or the compiler output cannot be interpreted
- **THEN** the check exits non-zero and says that the blocks were not checked

### Requirement: Versioned external APIs are pinned

A skill whose content targets an external API **or command-line tool** with breaking releases SHALL
state the exact versions it was verified against, and SHALL name any known upcoming rename or removal
that will invalidate it. For a skill that instructs the agent to run a CLI, the commands and flags it
prescribes SHALL be probed against that tool before publication.

Every `SKILL.md` SHALL carry exactly one of two literal declarations, placed where a reader meets it
before the first rule: a `Verified against` block naming each tool and the version it was probed
against, what was run, and the probe date written as the literal `Probed on YYYY-MM-DD`, which
SHALL be a real calendar date that is neither in the future nor earlier than the repository's first
commit; or the sentence `does not depend on a tool
version` followed by the reason. The date MAY be the recorded probe's when the block names the change
or commit that recorded it. A `Verified against` block SHALL name only versions the claims were actually probed
against, and SHALL name the part of the skill that was not probed rather than cover it by implication.
A version written for a run nobody made is a defect, not a pin. The declaration is an exit for
process skills: a skill carrying 40 or more fenced lines against a versioned API SHALL carry the
block unless it defers to a local source of truth it instructs the reader to open first.

#### Scenario: Reader can tell which era the code targets

- **WHEN** a skill documents a library API
- **THEN** the skill names the library versions its examples were verified against, rather than
  leaving the reader to infer it

#### Scenario: A known breaking change is disclosed, not silently absorbed

- **WHEN** the upstream has announced a rename or removal affecting the skill's examples
- **THEN** the skill names it and where it applies, instead of presenting the current form as timeless

#### Scenario: Prescribed CLI commands are probed, not assumed

- **WHEN** a skill instructs the agent to run a command with specific subcommands and flags
- **THEN** each subcommand and flag is checked against the installed tool before publication, and the
  tool version the check ran against is recorded

#### Scenario: Tool guidance contradicted by the tool is corrected, not repeated

- **WHEN** a tool's own output advertises behaviour its implementation does not deliver
- **THEN** the skill states the probed behaviour and the version it holds for, rather than repeating
  the tool's claim

#### Scenario: Every skill declares its relationship to versions

- **WHEN** a `SKILL.md` carries neither the literal `Verified against` nor the literal
  `does not depend on a tool version`
- **THEN** the validator reports it under C5, whatever amount of fenced code the skill carries

#### Scenario: A loose version mention is not a pin

- **WHEN** a skill names a version only in passing (`Probed on CLI 1.6.0`, `targets v0.0.54`,
  `needs CSP >= 0.1.78`) and carries no literal `Verified against`
- **THEN** the validator reports it under C5, because a reader cannot tell a pin from a mention

#### Scenario: A code-heavy skill does not exit by declaration

- **WHEN** a skill carries 40 or more fenced lines, names a versioned API, declares that it does not
  depend on a tool version, and does not defer to a local source of truth
- **THEN** the validator reports the declaration as contradicted by the skill's own code

#### Scenario: A partial probe names its boundary

- **WHEN** only part of a skill's surface could be probed — public API stubs or source, but not the
  runtime that executes them
- **THEN** the `Verified against` block names what was probed, against which artifact and version,
  and states what was not probed, instead of letting the pin cover the whole skill

#### Scenario: A pin carries the date it was probed

- **WHEN** a `Verified against` block — the text from that line to the next blank line — carries no
  ISO date (`YYYY-MM-DD`)
- **THEN** the validator reports it under C5, because a pin with no date does not say when it
  stopped being trustworthy

#### Scenario: The probe date is named as such

- **WHEN** a `Verified against` block — normalised by stripping the blockquote prefix and joining
  its lines — carries ISO dates but no `Probed on YYYY-MM-DD` (or `probed on YYYY-MM-DD`)
- **THEN** the validator reports it under C5, because a date of a commit or a release the block
  cites does not stand in for the date the probe ran

#### Scenario: A line wrap does not fail a correct block

- **WHEN** the wrap leaves `Probed on` at the end of one blockquote line and the date at the start of
  the next
- **THEN** the validator, matching on the normalised block, stays silent

#### Scenario: An impossible probe date is a defect

- **WHEN** the date following `Probed on` is not a calendar date, is later than the day of the check
  (UTC), or is earlier than the repository's first commit
- **THEN** the validator reports it under C5 naming the rule it broke, because a date that cannot be
  true tells the reader nothing about how old the pin is

#### Scenario: Dates the block merely cites are not probe dates

- **WHEN** the block names the date of a commit, release or measurement run it cites, outside the
  `Probed on` literal
- **THEN** the validator leaves that date alone, judging only what the block claims as its probe date

### Requirement: Authoring rules are machine-enforced

The mechanically checkable authoring rules SHALL be enforced by a script wired into CI, and that
script SHALL carry a self-test that injects one known defect per check and asserts detection. Rules
that cannot be checked mechanically SHALL be identified as review-only rather than left to imply
coverage. A check that covers only **part** of its rule SHALL state the uncovered part in the check
itself, so that a passing run is not read as full coverage.

Conformance with an external standard the catalog claims SHALL be measured by two independent
paths: the catalog's own check, which the self-test can break on purpose, and the standard's
reference validator, pinned to an exact version and run over every skill in CI. The pin SHALL carry
the reason it exists next to it, because a blocking gate on an unpinned upstream fails the build on
someone else's release schedule.

The cross-reference rules — every reference file reachable from `SKILL.md`, no path that resolves
only in a full checkout, every description carrying a boundary clause — SHALL be among the checks
the script enforces, each with its own injected defect in the self-test and its uncovered part
declared in the check.

A detector a skill ships under its own `references/` for consumers to run SHALL be held to the same
rules as the catalog's validators: its self-test SHALL run in CI. A defect found in the field that
such a detector did not report SHALL enter its self-test as an injected case before the fix is made,
so the self-test fails first and a later regression of the fix is caught by it.

#### Scenario: A violation fails the build

- **WHEN** a change introduces a broken reference, an unparseable code block, a mistagged fence, a
  description that contradicts its body, or a `description` or `compatibility` longer than the
  standard allows
- **THEN** the CI validate job fails and names the skill, the check and the offending content

#### Scenario: A disabled check is caught

- **WHEN** a change to the validator silently stops one of its checks from firing
- **THEN** the self-test fails, because a catalog with zero findings and a check that cannot fire are
  otherwise indistinguishable

#### Scenario: A missing tool is reported, not passed over

- **WHEN** a checker dependency is unavailable in the environment
- **THEN** the affected check is reported as skipped in the output instead of counting as a pass

#### Scenario: Partial coverage is declared, not implied

- **WHEN** a check enforces its rule only under some condition (a size threshold, a file type, a
  language it can parse)
- **THEN** the condition and what escapes it are stated in the check, and skills falling outside it
  are reviewed by hand rather than assumed compliant

#### Scenario: The frontmatter-limits check is itself gated

- **WHEN** the self-test injects a `description` of more than 1024 parsed characters into a copy of
  the catalog
- **THEN** the validator reports the frontmatter-limits check for that skill, and a validator that
  stays silent fails the self-test

#### Scenario: The reference validator runs pinned, over every skill

- **WHEN** the CI validate job runs
- **THEN** the standard's reference validator, installed at an exact pinned version, is executed
  once per `skills/<name>/` directory and any finding fails the job, and the step states what the
  reference validator covers and what it leaves to the catalog's own checks

#### Scenario: The cross-reference checks are themselves gated

- **WHEN** the self-test injects, into a copy of the catalog, a `*.md` under `references/` that no
  file links, a `<other-skill>/references/<file>` path without the `skills/` prefix, and a
  description with neither a "Do NOT use" clause nor a redirect naming a sibling skill
- **THEN** the validator reports the orphan-reference (C11), out-of-skill-path (C12) and
  anti-trigger-clause (C13) checks respectively, each check states in its own text the exact phrase
  list or path forms it judges and what it leaves to review, and a validator silent on any of the
  three fails the self-test

#### Scenario: A detector shipped inside a skill is gated in CI

- **WHEN** a skill ships a detector with `--selftest` under `references/`
- **THEN** the CI validate job runs that self-test, and a self-test that no job runs counts as a
  missing gate rather than as coverage

#### Scenario: A field miss becomes an injected case

- **WHEN** a consumer repository finds a defect a shipped detector should have reported and did not
- **THEN** the defect enters the detector's self-test as an injected case that fails before the fix
  and passes after it, and the rule text states any limit the fix leaves in place

### Requirement: Checklists are scored against field defects

A skill that prescribes a checklist or a rite SHALL be scored against defects actually found in the
field, and every class the checklist would have missed SHALL be added together with the defect that
earned it. A checklist item without a traceable origin SHALL NOT be added.

A skill that prescribes a **step** SHALL also give the command that performs it whenever a plausible
wrong command exists, and SHALL name the wrong one. A step stated without a method is executed by
whatever command looks obvious, which is how a wrong one becomes the de facto instruction.

#### Scenario: A missed class is added with its provenance

- **WHEN** a defect is found by some means other than the checklist that claims to cover its area
- **THEN** the class it belongs to is added to the checklist, recorded with the defect that earned it
- **AND** an item that cannot name the defect behind it is removed rather than kept

#### Scenario: The scoring is stated, not implied

- **WHEN** a checklist is revised after an audit
- **THEN** the change records which defects were scored against it and which of them it would have
  caught as previously written

#### Scenario: A prescribed step carries its command

- **WHEN** a step instructs the agent to check, resolve or look something up, and more than one
  command could plausibly do it
- **THEN** the correct command is given, and any plausible-but-wrong alternative is named as forbidden
  with the failure it produces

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

### Requirement: No runtime is not an excuse

A skill whose subject cannot be exercised in the working environment SHALL still be audited by
reading its doctrine in full, by applying the adversarial defect classes from `bug-hunter`, and by
probing whatever part of its claims is publicly verifiable. Leaving such a skill at mechanical
validation only SHALL be recorded as a gap, never treated as complete.

#### Scenario: A public claim is probed even when the runtime is absent

- **WHEN** a skill pins a version, names an upstream target framework, or asserts that a type or API
  is present or absent in a runtime
- **THEN** the claim is checked against the public source (release tag, manifest, upstream file)
  before the skill is considered audited

#### Scenario: An internal contradiction is found without running anything

- **WHEN** two statements in the same skill cannot both hold — a prescribed default that violates a
  constraint stated elsewhere in the file
- **THEN** the contradiction is resolved against the probed evidence, and the losing statement is
  corrected rather than left for the runtime to expose

#### Scenario: An unaudited skill is reported, not silently counted as done

- **WHEN** an audit cannot reach a skill's subject at all
- **THEN** the coverage report names the skill and what is missing, instead of reporting a total that
  implies it was covered

### Requirement: The catalog carries no credentials

The repository SHALL be scanned for credentials by a script wired into CI. The gate SHALL run against
the **working tree**, which can be kept clean; a separate on-demand mode SHALL report findings in the
full git history without gating, because a secret already published cannot be removed by a later
commit and a gate that can never pass is one contributors learn to ignore.

Both modes SHALL read every text file git lists, whatever its name or suffix, dotfiles included; the
working-tree mode also reads untracked files that are not ignored. A binary file is skipped and SHALL be
counted in the output. A file that cannot be read, or a directory that is not a repository, SHALL make
the scan exit with an error instead of passing.

A finding SHALL name the file, the line and the class, and SHALL NOT print the matched value or any part
of it, because the output goes to the CI log.

Findings that are operational detail rather than credentials — IPv4 addresses, public or private,
internal hostnames — SHALL be reported distinctly and SHALL NOT fail the build.

A credential SHALL be reported whether it comes after a real line break or tab or after an escaped one: `\n`,
`\t` and `\r` written as two characters, and the hexadecimal forms of the same three characters (`\x0a`,
`\u000a`). One definition SHALL say which escapes count, for every class. What the text shows without that
definition SHALL still be reported, and a credential SHALL NOT be read through an escaped break.
Escapes left out, and an assigned secret whose quotes are escaped, SHALL be named in the script's known
limits.

The scanner SHALL carry a self-test, wired into CI beside the scan, that injects one credential per
pattern it claims to detect and asserts each class is reported, including a credential preceded by a
word the placeholder filter recognises and one wrapped in angle brackets, because the filter that
silences documentation placeholders SHALL apply to the matched token only and never to the text
around it. The self-test SHALL build its samples at run time rather than carry them as literals, so
the scanner's own source does not fail the scan. The pattern set SHALL cover fine-grained GitHub
tokens (`github_pat_`) and `sk-`-prefixed API keys in addition to the classic classes.

#### Scenario: A credential added to the tree fails the build

- **WHEN** a change introduces an API key, token, private key, JWT or a connection string carrying a
  password into any tracked text file
- **THEN** the CI secret scan fails and names the file and the matched class

#### Scenario: A credential in a file without a known suffix fails the build

- **WHEN** a token is written to a `.rs` file, a `.html` file, a file without a suffix, or a `.env` at the
  root or in a subdirectory
- **THEN** the scan fails and names the file and the line

#### Scenario: The finding does not leak the secret

- **WHEN** the scan reports a credential
- **THEN** its output carries the file, the line and the class, and the matched value appears nowhere in it

#### Scenario: A four-part version does not fail the build

- **WHEN** a tracked file names a version such as `1.0.85.0`
- **THEN** it is at most reported as operational detail and the scan passes

#### Scenario: A scan that could not read is not a pass

- **WHEN** a listed file cannot be read or the directory is not a git repository
- **THEN** the scan exits non-zero and says what was not read

#### Scenario: An example credential is written so it cannot be mistaken for one

- **WHEN** documentation needs to show a connection string or a secret-shaped value
- **THEN** it uses an unmistakable placeholder, so the scanner does not have to guess and a reader
  cannot copy something that looks real

#### Scenario: History is reported, not gated

- **WHEN** the history contains a finding that a later commit already removed from the tree
- **THEN** the audit mode reports it with its class, and the build is not failed by it

#### Scenario: A credential after a placeholder word is still a credential

- **WHEN** a real-shaped token is written after the word `test` (`test_token = ghp_…`) or between
  angle brackets (`<ghp_…>`)
- **THEN** the scanner reports it, because the placeholder filter is applied to the token and not to
  the forty characters before it

#### Scenario: A scanner pattern that cannot fire is caught

- **WHEN** a change to the scanner silently stops one of its patterns from matching its sample
- **THEN** `--selftest` fails naming the pattern, because a clean tree and a pattern that cannot fire
  are otherwise indistinguishable

#### Scenario: A credential right after an escaped line break

- **WHEN** a one-line `.env` or a JSON string carries a credential right after `\n`, `\t` or `\r` written as two
  characters
- **THEN** the scan fails and names the file, the line and the class, and its output does not contain the value

#### Scenario: A placeholder before an escaped line break

- **WHEN** a connection string with a placeholder word is followed, after an escaped line break, by one with a
  real password
- **THEN** the second one is reported

#### Scenario: A longer word with the shape of a key inside

- **WHEN** the shape of a key that needs a word boundary comes right after a letter, a digit or an underscore that is not part of an escape
- **THEN** the scanner reports nothing for it

### Requirement: A skill's version moves with its content

A pull request that changes any path under `skills/<name>/` — the `SKILL.md` body, a file under
`references/`, anything the skill owns — SHALL raise that skill's `metadata.version` above the value
on the base revision, or SHALL carry one pull-request-wide line `Skill-version: none — <reason>` in
its body, with a reason at least as long as the spec-rite waiver requires. The rule SHALL be measured
by a script wired into CI that diffs the branch against its base, so that the promise `README.md`
makes to contributors — "bump it when that skill's behavior changes" — is enforced and not merely
stated.

The gate SHALL read the diff, not the working tree: a skill whose only change is the `  version:`
line itself is not a content change; a skill with no `SKILL.md` on the base is new and has nothing to
move from; a diff confined to the generated trees (`claude/`, `codex/`, `cursor/`, `copilot/`,
`plugins/`) is not a skill edit. A version that moves **backwards** SHALL be a finding regardless of
any waiver, because no reason makes a lower number correct.

The waiver is authored by whoever opened the pull request and SHALL be matched as text at the start
of a line, never executed or interpolated, and read from the event payload the runner writes rather
than through a step's environment, the same way the spec-rite waiver is read.

The gate SHALL carry a self-test that injects one defect per rule and asserts detection, and SHALL
state in its own header what it does not cover: it proves the number moved, not that the movement
was the right magnitude or that the waiver's reason is honest.

#### Scenario: An edited skill without a bump fails

- **WHEN** a pull request changes `skills/backlog/SKILL.md` and `metadata.version` reads `1.5.0` on
  both the base and the head, and the body carries no `Skill-version:` line
- **THEN** the CI validate job fails naming the skill, the base version, the head version, and the
  two exits — bump the version above `1.5.0`, or add `Skill-version: none — <reason>` to the body

#### Scenario: A pull-request-wide waiver covers every edited skill

- **WHEN** a pull request edits twelve skills without moving any `metadata.version` and its body
  carries one line `Skill-version: none — cross-reference line added to each skill, no rule changed`
- **THEN** the gate stays silent for all twelve, because the waiver is read once for the whole diff

#### Scenario: A waiver without a usable reason fails

- **WHEN** the body carries `Skill-version: none` alone, or with a reason shorter than the shared
  minimum
- **THEN** the gate fails naming the missing reason, not the missing bump

#### Scenario: A new skill passes

- **WHEN** a pull request adds `skills/new-skill/SKILL.md` and no `SKILL.md` exists for it on the base
- **THEN** the gate stays silent for that skill, because there is no previous version to move from

#### Scenario: A wrapper-only diff passes

- **WHEN** a pull request changes only files under `claude/skills/<name>/` or
  `plugins/<group>/skills/<name>/` and nothing under `skills/<name>/`
- **THEN** the gate stays silent, because generated trees are never counted as skill edits

#### Scenario: A version that moves backwards fails even with a waiver

- **WHEN** a pull request changes `skills/x/SKILL.md` and `metadata.version` goes from `1.8.0` to
  `1.7.0`, with or without a `Skill-version: none — <reason>` line in the body
- **THEN** the gate fails naming the regression

#### Scenario: The gate skips on push events and says so

- **WHEN** the CI job runs on an event that is not `pull_request` (a push to `master`)
- **THEN** the gate prints that it skipped and why, and exits successfully, because there is no
  pull request body to read and no base to diff against

### Requirement: Cross-skill references resolve in every install form

A skill SHALL be written so that every path it cites resolves, or is recognisable as belonging to
another skill, in every form the catalog is installed in: a full clone with symlinks, `npx skills
add` (which copies one `skills/<name>/` directory), a category plugin group (which copies the skills
of one group), and the Cursor and Copilot wrappers the README instructs users to copy alone.

- A reference to another skill SHALL name that skill in prose and, when it points at a file, SHALL
  use the repository-root form `skills/<skill>/references/<file>` and say that the file lives in that
  skill. The form `<skill>/references/<file>` with no `skills/` prefix SHALL NOT be used: it
  resolves in no install form, the clone included.
- A path outside `skills/` — `research/`, `claude/global/hooks/`, any entry only a clone carries —
  SHALL be written as the repository URL.
- Every `*.md` under a skill's `references/` directory, recursively, SHALL be reachable from that
  skill's `SKILL.md`: linked directly, or linked from a reference file that is itself reachable. A
  `README.md` inside a `references/` subdirectory counts as an index once it is linked.
- The generated Cursor and Copilot wrappers SHALL point at `references/` through the repository URL,
  never through a path relative to the catalog tree; a wrapper that links its own `SKILL.md`
  instead of inlining it (the Copilot wrapper) SHALL point at that file through the repository
  URL as well, for the same reason.

#### Scenario: Clone or symlink install

- **WHEN** a skill installed from a clone (directly or through `~/.claude/skills/<name>` symlinks)
  cites `skills/<other>/references/<file>`
- **THEN** the path resolves from the repository root, because the symlink target lives inside the
  clone, and the validator's path check (C1) verifies the file exists

#### Scenario: npx skills install

- **WHEN** `npx skills add` has copied only `skills/<name>/` and the skill cites a file of another
  skill
- **THEN** every path under the skill's own directory resolves, and the cross-skill path is
  recognisable by its `skills/<other>/` prefix and by the sentence naming `<other>`, so the reader
  installs that skill instead of following a dead relative path

#### Scenario: Plugin group install

- **WHEN** a skill in one plugin group cites a reference file of a skill that lives in another group
- **THEN** the sentence names the skill to install and the path is written in the canonical form;
  the path is not read as a promise that the file is present in this group

#### Scenario: Cursor or Copilot copy

- **WHEN** a `cursor/rules/<name>.mdc` or `copilot/instructions/<name>.instructions.md` is copied
  alone into a project, as the README instructs
- **THEN** every `references/` link inside it is a repository URL that resolves without the catalog
  tree, and `generate.sh` produces that URL from the canonical `references/` link

#### Scenario: A wrapper copied alone links its own SKILL.md by repository URL

- **WHEN** a `copilot/instructions/<name>.instructions.md` is copied alone into a project's
  `.github/instructions/`, as the README instructs, and the assistant follows its link to the
  canonical `SKILL.md`
- **THEN** that link is `https://github.com/solvelab/ai-skills/blob/master/skills/<name>/SKILL.md`,
  which resolves without the catalog tree, and no generated Copilot wrapper carries a
  `../../skills/` path

#### Scenario: A path only a clone carries is written as a URL

- **WHEN** a skill needs to point at something outside `skills/` — a research directory, a hook
  shipped under `claude/global/`
- **THEN** it writes the repository URL, and the validator reports a bare `research/…` or
  `claude/…` path as an out-of-skill path (C12)

#### Scenario: A reference file nobody links is caught

- **WHEN** a `*.md` is added under `references/` and neither `SKILL.md` nor any reachable reference
  links it
- **THEN** the validator reports it as an orphan reference (C11), because a file nobody points at is
  a file nobody loads

### Requirement: Version-scoped rules move with the pin

A rule in a skill that holds only for a range of versions of the tool or runtime the skill targets
SHALL state that range next to the rule, and SHALL be lifted or re-scoped in the same change that
moves the skill's `Verified against` pin out of that range. A rule written as timeless whose premise
is a version fact is a defect once the pin moves.

#### Scenario: A ban that depends on the runtime names the runtime

- **WHEN** a skill forbids a construct because the pinned runtime lacks a type, API or behaviour
- **THEN** the rule names the runtime range in which that premise holds, rather than presenting the
  ban as unconditional

#### Scenario: Moving the pin re-derives the scoped rules

- **WHEN** a change moves a skill's `Verified against` pin to a version where a scoped rule's premise
  no longer holds
- **THEN** that change lifts or re-scopes the rule and records the probe that decided it, instead of
  carrying the rule forward unchanged

#### Scenario: A replicated rule moves everywhere it lives

- **WHEN** the scoped rule is also cited as an example in another skill (a bug-hunter track, a
  checklist)
- **THEN** the same change scopes the example there, so the two skills do not disagree about the
  same runtime

### Requirement: A prescribed verification states what passes

A skill that tells the reader to verify a step SHALL state the value that passes, not only the
command and the output it prints. A verification whose expected result is satisfied by any run of the
command does not verify; it reassures, which is worse than no verification because it consumes the
reader's attention and returns nothing.

Where one command's output distinguishes failures that need opposite remedies, the skill SHALL
prescribe a table mapping each observable result to its meaning, rather than a single "expected"
line that can only describe the success case.

This applies to a skill's **examples** as much as to its instructions: an example is what a reader
copies, so an expected-output line written there is a prescription. A stated result that describes an
**absence** — "without errors", "no failures", "cleanly" — is not a passing value, because nothing
observable distinguishes it from a run that failed in a way the reader did not think to look for.

#### Scenario: A version probe names the version that passes

- **WHEN** a skill prescribes a command whose purpose is to establish that a dependency is present at
  a supported version
- **THEN** the prescribed step states the minimum or the range that passes, so that a reader running
  it against an unsupported version fails the step instead of continuing

#### Scenario: An expected output that any run satisfies is a defect

- **WHEN** the expected result of a prescribed verification is a shape the command prints regardless
  of whether the underlying condition holds
- **THEN** it is treated as a missing criterion and rewritten to name the passing value, because the
  step as written cannot fail

#### Scenario: Opposite remedies get a table, not a line

- **WHEN** one prescribed command has results that mean different failures and call for different
  fixes
- **THEN** the skill maps each result to its meaning and its remedy in a table, instead of naming
  only the success case and leaving the reader to guess which failure they hit

#### Scenario: The criterion is reviewed by hand, and that is declared

- **WHEN** a skill adds or edits a prescribed verification
- **THEN** the criterion is reviewed by a human, and the skill's change records that no validator
  covers this rule, because distinguishing a criterion from a shape description in prose is a
  judgement a checker would get wrong in both directions

#### Scenario: An example carries the same obligation as an instruction

- **WHEN** a skill's reference examples show a command followed by an expected-output line
- **THEN** that line names an observable value, because a reader imitates the example rather than
  re-deriving the rule from the skill body

#### Scenario: An absence is not a passing value

- **WHEN** a prescribed result is stated as the absence of a problem — "without errors", "no
  failures", "disappears cleanly"
- **THEN** it is rewritten to name what the reader sees when the step succeeded: the lines that
  appear, the segments that are gone, the exact string printed

### Requirement: A review-only rule records the measurement that made it review-only

A catalog rule that ships without a validator SHALL record the measurement that produced that
verdict: the draft detector's findings, how many survived hand confirmation, how many were false
positives, and the sample the count was taken on. The bare label "review-only" is not sufficient,
because it is indistinguishable from a rule whose detector was never attempted.

The measurement SHALL be taken against a real repository the rule was drawn from, not a fixture. A
fixture proves the regex; only a repository proves the rule.

A rule whose draft detector produces a high false-positive rate SHALL ship review-only rather than
with the detector. A gate that fails without a defect is switched off in its first week, and a rule
enforced by a switched-off gate is worse than a rule with no gate at all, because it reads as
covered.

#### Scenario: A rule shipping without a validator carries its numbers

- **WHEN** a change publishes a doctrine rule and marks it review-only
- **THEN** the rule records the draft detector's findings, the hand-confirmed defects, the false
  positives and the sample, so a later reader can re-run the measurement instead of re-deciding it

#### Scenario: The label alone is treated as missing evidence

- **WHEN** a rule is marked review-only with no measurement beside it
- **THEN** it is treated the same as an unverified claim: either the measurement is taken, or the
  rule states explicitly that no detector was attempted and why

#### Scenario: A high false-positive rate decides against the gate

- **WHEN** a draft detector's findings are mostly false positives on the sample repository
- **THEN** the rule ships review-only and the measurement is recorded, rather than the detector
  shipping and the rule being enforced by a gate that reprove correct documents

#### Scenario: The sample is a repository, not a fixture

- **WHEN** the measurement behind a review-only verdict is recorded
- **THEN** it names the repository and the commit it was taken at, because a fixture built to
  exercise the detector cannot show what the detector does to documents nobody wrote for it

### Requirement: A published checkable rule holds on the skill that publishes it

Where the catalog publishes an organization rule together with a script that measures it, the skill
that publishes both SHALL pass that script. A rule its own author does not follow is a preference
with a citation attached, and a reference file that violates it teaches the violation: the file the
model imitates is the file the model reproduces.

Where a document legitimately cannot satisfy such a rule, the exemption SHALL be written down — in
the document, in the detector's own exclusion argument, or in the rule's stated limits — never left
as a silent finding that readers learn to scroll past.

A rule SHALL NOT be relaxed in order to make the publishing skill pass. The rule and its detector
are measured artifacts; the skill is the consumer that has to meet them.

#### Scenario: The skill that ships a detector is measured by it

- **WHEN** a skill publishes an organization rule and the script that checks it
- **THEN** running that script over the skill's own directory reports no finding
- **AND** a finding there is fixed in the skill, not by loosening the rule

#### Scenario: A reference file teaches by its own shape

- **WHEN** a reference file exists to be imitated — a template, a skeleton, a worked example
- **THEN** it satisfies the rules the same skill publishes, because a consumer copies the shape
  before reading the rule

#### Scenario: A document that cannot satisfy the rule says so

- **WHEN** a document genuinely cannot meet a published rule — a one-shot record that owes no index,
  a table whose cells are irreducible
- **THEN** the exemption is written where a reader meets it, and the reason is stated
- **AND** it is not left as an unexplained finding in the detector's output

### Requirement: The credential scan recognises NKEY seeds

The credential scanner SHALL report an NKEY seed of every type (user, account, operator, server, cluster, curve) as a
credential. The checksum the seed carries SHALL decide whether it is real, and the placeholder word filter SHALL NOT
silence this class, because a placeholder word can occur by chance in base32 text.

#### Scenario: A seed of any type

- **WHEN** a file the scanner reads carries a seed of one of the six types
- **THEN** the scan fails and names the file and the line, and its output does not contain the seed

#### Scenario: A public key

- **WHEN** a file carries an NKEY public key
- **THEN** the scanner reports nothing for it

#### Scenario: A made-up seed

- **WHEN** a script or a page shows the shape with a text whose checksum does not hold, such as `SU` and 56 `A`
- **THEN** the scanner reports nothing for it

#### Scenario: A real seed that spells a placeholder word

- **WHEN** a valid seed contains `TEST`, `FAKE` or `XXX`
- **THEN** it is still reported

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

