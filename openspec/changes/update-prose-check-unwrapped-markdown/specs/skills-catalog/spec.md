## MODIFIED Requirements

### Requirement: Backlog item creation skill

The catalog SHALL provide a `backlog` skill that turns a natural-language idea into a structured
GitHub issue added to a configured GitHub Project v2 with fields filled, using only per-target
config files (repo `.github/backlog.yml` or workspace-root `backlog.yml`) and the user's own `gh`
CLI authentication. The skill SHALL contain no user-, org- or project-specific data.

An item that produces code SHALL carry an *Execution profile* section naming, per slice, the tier
and the reason, by the criterion of `agent-delegation`, without naming models. The skill's config
reference SHALL define an optional `execution` key that maps each tier to a model and an effort and
sets a ceiling tier, and a config without the key SHALL keep working.

The language of the item, title, headings and body alike, SHALL come from the first source that
answers: the user's rules, what the repository declares in its own rules file or in `.code-locale`,
the language of its README. When none answers the skill SHALL ask. The language of the conversation
SHALL NOT be a source. The preview SHALL name the language and the source that decided it. When the
conversation is in another language, the preview SHALL open with a summary in the conversation's
language that carries everything the approval covers: title, goal, scope, what stays out, acceptance
criteria, field values and the spec verdict, with the full body beside it.

Before creating the issue the skill SHALL run the prose detector of `code-locale` on the body and
rewrite every fragment it reports, advisory ones included, because in Markdown the detector never
fails the run. It SHALL read the title, the headings and the tables itself, which the detector does
not measure. A run that measured no fragment SHALL be read as not measured, never as clean. A language
the detector does not know, a detector that is not installed, or a run that measured nothing SHALL be
reported in the preview and SHALL NOT block the creation.

#### Scenario: Repo mode creation

- **WHEN** `/backlog <idea>` runs inside a git repository containing `.github/backlog.yml`
- **THEN** the skill drafts a structured issue enriched with real repository context, shows a
  preview, and only after approval creates the issue in that repository and adds it to the
  configured Project with mapped fields set

#### Scenario: Workspace mode creation

- **WHEN** `/backlog <idea>` runs in a directory that is not a git repository but contains multiple
  repositories of one org, with `backlog.yml` at its root
- **THEN** the skill analyzes which repositories the idea affects, includes an Affected
  repositories section, and creates the issue in the primary affected repository (or the
  `issues_repo` override), adding it to the org's configured Project

#### Scenario: Missing Project scopes abort cleanly

- **WHEN** the authenticated `gh` token lacks the `project` scope
- **THEN** the skill stops before any write, printing the exact
  `gh auth refresh -s project,read:project` remediation

#### Scenario: First run without config launches the wizard

- **WHEN** `/backlog <idea>` runs where no config file exists
- **THEN** the skill discovers the owner from git remotes, lists that owner's Projects, maps fields
  by name after the user picks one, and writes the config file before proceeding

#### Scenario: The item records how hard each slice is

- **WHEN** the drafted item produces code
- **THEN** the preview shows an *Execution profile* with a tier and a one-line reason per slice
- **AND** no model name appears in it

#### Scenario: The chat and the item are in different languages

- **WHEN** the idea is given in Portuguese and the user's rules say that issues are in English
- **THEN** the title, the headings and the body of the item are in English
- **AND** the preview opens with a summary in Portuguese and names the language and the rule that decided it

#### Scenario: A repository that works in another language keeps it

- **WHEN** no rule of the user fixes the language of issues and the README of the repository is in Portuguese
- **THEN** the item is created in Portuguese, whatever the language of the conversation

#### Scenario: A fragment in the wrong language is fixed before the creation

- **WHEN** the detector exits zero and reports an advisory fragment in the drafted body
- **THEN** the fragment is rewritten and the detector runs again before the issue is created

#### Scenario: The detector cannot measure the language

- **WHEN** the language of the item is one the detector does not accept, or the detector is not installed
- **THEN** the preview says that the language was not measured, and the creation goes on after the approval

#### Scenario: A run that measured nothing is not a clean run

- **WHEN** the detector reports zero findings, no advisory and zero measured fragments for the drafted body
- **THEN** the preview says that the language was not measured, instead of saying that nothing was found

### Requirement: Code locale has a canonical home

The catalog SHALL contain one skill that governs which natural language each artifact of a change is
written in. It SHALL draw the boundary by what consumes the artifact, not by who wrote it: prose read
by humans — commit subjects and bodies, pull-request and issue text, documentation, code comments,
user-facing strings — follows the repository's working language, while anything a machine parses —
identifiers, file and module names, REST path segments and query parameters, database tables,
columns and indexes, enum values, event and topic names, configuration keys, structured-log field
keys and test names — is English and ASCII. The user's rules MAY fix the language of the issue tracker
for every repository; that language then wins over the repository's working language, for issue text only.

The doctrine SHALL be stack-agnostic. Skills that state a format-level naming convention for one
stack — a test-method naming pattern, a DTO naming triple, a config-file naming scheme — SHALL keep
that text and link to the canonical skill for the language rule rather than restating it.

The canonical skill SHALL ship the means of adopting the rule **per repository**, not only the
detector: a git pre-commit hook and a continuous-integration step, each copyable into a target
repository without cloning the catalog and without an assistant in the loop. Both SHALL invoke the
shipped detector rather than reimplement any of its tiers, and SHALL measure only the lines the
change adds. Whenever either artifact downloads the detector it SHALL do so from a tagged release of
the catalog — never from its default branch — and SHALL verify the file's digest before running it,
with the pin and its bump rule stated beside it; the hook MAY instead run a detector the machine
already holds (an explicit path, or the catalog's local clone) and SHALL state in its header that
those sources carry no pin. Both SHALL fix the shape of the diff they read so that a repository's or
a user's git configuration cannot empty it or alter its paths, and neither SHALL approve when it
could not measure — a diff command that fails, or a detector that exits without completing its scan,
fails the commit or the step. A line the change adds inside a comment or docstring SHALL be read as prose
even when the block opens above the part of the file the diff shows. Each SHALL declare, in its own header, what it does not cover, and
SHALL name the exits the doctrine already defines — the inline waiver, the allowlist file, and the
deliberate bypass — so that a refused commit or a failed pull request tells its author what to do
next. The skill SHALL state which layer catches what: a session hook measures
the assistant's write, the pre-commit hook measures the human's commit, and the CI step measures the
pull request regardless of how it was produced.

The prose half of the rule SHALL be measurable too, where a repository asks for it: a declaration
file at the repository root (`.code-locale`, one `key: value` per line) names the working language
of its prose, and the canonical skill SHALL ship a second detector that reads comments, docstrings
and Markdown paragraphs through the same language tables as the identifier detector — imported,
never duplicated — and classifies each fragment by closed lists of function words for the two
languages it knows, lists that share no word and ship beside it with their provenance. Without the
declaration the prose direction SHALL be silent at every layer — detector, session hooks,
pre-commit hook, CI step — and SHALL say so when asked; a declaration with a value the detector
does not know SHALL be an error naming the file and the accepted values, never a silent pass. The
prose detector SHALL count what it skips (short, code-like, quoted, unknown) and report those
counts, so that zero findings is never read as full compliance; it SHALL measure a Markdown file
whatever the length of its lines, because prose is often written without line breaks inside a paragraph,
and SHALL apply the minified-file exclusion to source files only; it SHALL gate only a comment or
docstring with strong evidence of the wrong language, keep Markdown and weak evidence advisory,
honour the same inline waiver and the same allowlist file the identifier detector honours, and
declare in its own header what it does not measure — user-facing strings and log messages, languages
other than the two it knows, text inside code fences. The pre-commit hook and the CI step SHALL run
it on the added lines only where the declaration exists. The catalog itself SHALL NOT declare a
prose language, and the skill SHALL say why: its README is English and its change records are
Portuguese.

#### Scenario: A prose rule and an identifier rule do not collide

- **WHEN** a repository's convention is to write commit subjects, issues and documentation in a
  language other than English
- **THEN** that convention is preserved, and only the machine layer is required to be English
- **AND** the skills carrying the prose rules gain a scope clause and a link, rather than being
  rewritten

#### Scenario: An untranslatable domain term is kept and enumerated

- **WHEN** a domain term has legal or regulatory meaning and no faithful English translation
- **THEN** the term is kept, ASCII-folded, inside English grammar
- **AND** it is legitimate only when the change's glossary lists it or the code carries an inline
  waiver naming the reason, so that "it is a domain term" cannot become an unbounded exception

#### Scenario: A foreign payload is mirrored at the boundary, not carried inward

- **WHEN** an external API's payload field names are in another language
- **THEN** those names are mirrored verbatim only inside the adapter or transport schema, and are
  translated to the English domain model at a single mapping point

#### Scenario: The translation decision is taken before implementation, not during it

- **WHEN** a backlog item written in another language will produce code
- **THEN** the item carries a glossary mapping each domain term to its identifier, with each row
  marked as harvested from the codebase or decided in the item
- **AND** the implementing agent takes names from that glossary instead of improvising a translation,
  and an unlisted term is raised as a question rather than translated on the spot

#### Scenario: Existing names migrate by tier rather than by rename

- **WHEN** a repository already contains identifiers in another language
- **THEN** the doctrine requires English only for new code, permits opportunistic renaming of
  internal names in files already being changed, and forbids renaming a contract-bearing name in
  place — routes, persisted columns, event names and deployed configuration keys change through an
  expand/contract window
- **AND** a whole-repository rename is named as the anti-pattern it is, because names referenced as
  strings fail silently at runtime

#### Scenario: A repository adopts the gate without the assistant

- **WHEN** the shipped pre-commit hook is installed in a repository and a commit is attempted whose
  staged diff adds an identifier in another language
- **THEN** the commit is refused with the detector's finding, and the message names the inline
  waiver, the allowlist file and the deliberate bypass
- **AND** the same commit with the inline waiver on the offending line is accepted
- **AND** the shipped CI step, pasted into that repository's workflow, fails a pull request whose
  added lines carry such an identifier and passes one whose added lines are English, downloading the
  detector from a tagged release and verifying its digest before running it

#### Scenario: A gate that cannot measure does not approve

- **WHEN** the CI step's base revision is absent from the clone, or the hook's detector exits without
  printing its findings line, or a git configuration would replace or empty the diff the detector reads
- **THEN** the step or the commit fails, naming the cause, instead of reporting zero findings
- **AND** a commit whose staged diff renames a file to a name in another language is refused on the
  new path, and a staged hunk carrying non-UTF-8 bytes is measured rather than aborting the detector

#### Scenario: A declared repository measures the prose direction

- **WHEN** a repository carries `.code-locale` with `prose: pt-BR` and a Python file adds a comment
  of four or more words whose function words are English and none are Portuguese
- **THEN** the prose detector reports it as a gating finding naming the path, the line, the kind of
  fragment, the language it reads as and the declared one, and names the exits: the inline waiver on
  the line or the line above, and the path in the allowlist file
- **AND** a comment of four or more Portuguese words, a comment under four words, a fragment that
  is mostly identifiers, quoted spans and paths, and a Markdown paragraph in English produce no
  gating finding — the first passes, the next two are counted as skipped, the last is advisory

#### Scenario: Without the declaration the prose direction is silent

- **WHEN** no `.code-locale` is found walking up from the scanned root to the repository boundary
- **THEN** the prose detector, the session hooks, the pre-commit hook and the CI step report no
  prose finding and exit zero, the identifier direction is measured exactly as before, and the
  detector's explain mode states that the prose direction is off and how to declare it

#### Scenario: A declaration the detector cannot read is an error, not a pass

- **WHEN** `.code-locale` carries `prose:` with a value outside the accepted set
- **THEN** the detector exits with the usage code, naming the file and the accepted values, and the
  pre-commit hook refuses the commit for the same reason instead of approving an unmeasured diff

#### Scenario: The function-word lists are disjoint by construction

- **WHEN** the prose detector loads its two word lists, or its self-test runs
- **THEN** a word present in both lists fails the load and the self-test, so that a word both
  languages share can never count as evidence for either

#### Scenario: A line added in the middle of a docstring is prose

- **WHEN** a change adds a Portuguese line inside a docstring or a block comment whose opening is not in the diff's
  hunk, and the working tree holds the version the diff describes
- **THEN** the detector's diff mode reports nothing for that line, as its file mode does
- **AND** a Portuguese identifier added after the block, in the same hunk, is still reported at its own line

#### Scenario: The user's rules fix the language of the issue tracker

- **WHEN** the user's rules say that issues are in English and the repository's working language is Portuguese
- **THEN** the issue is in English, and commits, pull requests, documentation and comments stay in Portuguese

#### Scenario: An unwrapped Markdown paragraph is measured

- **WHEN** a Markdown file holds a paragraph on one line longer than the minified-file threshold
- **THEN** the prose detector measures every paragraph of the file, and reports the ones in the other language
- **AND** a source file with a line that long is still skipped and counted
