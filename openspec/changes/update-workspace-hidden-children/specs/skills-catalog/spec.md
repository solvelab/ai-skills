## MODIFIED Requirements

### Requirement: The development rite is enforced outside the model's discretion

The catalog SHALL state, in its portable global rules, that every code change starts as a backlog
item, and SHALL ship an enforcement artifact that fires without depending on the assistant noticing
the rule. The artifact SHALL inform rather than block: it never denies a tool call, and the user can
always waive the rite explicitly. Diagnosing, reading and answering SHALL remain unrestricted — the
rite applies only when code is going to change.

In a repository that runs a spec-driven workflow, the rite SHALL NOT end at the backlog item. The
spec artifact SHALL be named by the same enforcement artifact that names the backlog step, and the
naming SHALL be conditional on that workflow being present, so that the reminder stays silent where
it does not apply. A repository whose spec policy is unstated SHALL be treated as requiring the
artifact, so that the absence of a decision is not read as permission to skip it.

The workflow SHALL be looked for where the work belongs, not only in the working directory. When the
working directory is inside a repository, at any depth, the artifact SHALL look in the working
directory and in every directory above it up to that repository's root — the root found by walking
up the filesystem to the first repository marker, a directory or a file, so a linked work tree and a
submodule count, without calling the version-control tool — and the nearest directory that carries
the workflow's directory SHALL be the one that counts, which is how the workflow's own command-line
tool resolves its root. A repository whose root runs the workflow is then found from any depth, and
a working directory that carries the workflow below a root that does not keeps the sentence it
carries today. When the working directory is a workspace root — outside any repository, with
repositories as its direct subdirectories, a subdirectory whose name starts with `.` never counting as
one — the artifact SHALL look in each of those repositories
and SHALL name, in one sentence, the ones that run the workflow, staying silent about the spec rite
when none does. A directory outside any repository that carries the workflow's directory itself
SHALL keep the sentence, because the workflow does not require version control. The position of the
working directory SHALL NOT hide the workflow of the repository the work belongs to: a gate that
fails closed by doctrine must not fail open on the depth of the working directory.

The decision to ship without a spec artifact SHALL be a written one. A judgment made silently by the
assistant, or by a contributor in conversation, SHALL NOT satisfy the rite: the waiver SHALL exist as
a reviewable line in the pull request, and the gate SHALL be what reads it.

The enforcement artifact SHALL carry a self-test, exercised by the repository's own CI, that fixes
the decisions its design already assumes — what fires, what stays silent, and where the spec
sentence is appended — so that an edit to its signal list is measured rather than trusted. A
deliberately accepted false positive SHALL be fixed in that self-test as a case that fires, with the
recorded decision cited beside it, so that a well-meant correction cannot revert it unread. A
payload that is not a JSON object SHALL be ignored: the artifact exits zero with no output and no
traceback, because a hook that crashes on malformed input costs the turn it was meant to inform.
The self-test's cases SHALL NOT depend on the repository it happens to run in: every fixture that
stands for a repository carries the marker that stops the walk, and a case that needs a directory
outside any repository says so when the temporary directory cannot provide one, instead of passing
or failing on the runner's layout.

#### Scenario: A code-change request carries the rite into context

- **WHEN** a prompt asks for an implementation, fix, refactor or removal
- **THEN** the shipped `UserPromptSubmit` hook injects the rite reminder naming `/backlog` as the
  entry point and `/execute-backlog` as the second step
- **AND** the reminder states that diagnosis is free and that an approved plan is not a waiver

#### Scenario: The reminder names the spec rite only where it exists

- **WHEN** the prompt matches a code-change signal and the working directory, or a directory above it
  up to the root of the repository it is in, carries the spec-driven workflow's directory — whether
  the working directory is that root or a subdirectory at any depth below it
- **THEN** the reminder also names the spec artifact as a step that precedes the first edit outside
  that directory
- **AND** the same prompt in a repository where neither the working directory nor any directory up
  to its root carries that workflow produces the reminder without the spec sentence, so the added
  line never fires where it has no meaning

#### Scenario: The reminder is silent inside its own rite

- **WHEN** the prompt is already a rite command (`/backlog`, `/execute-backlog`), another slash
  command, or contains an explicit waiver
- **THEN** the hook produces no output, so the reminder never fires against the flow it enforces

#### Scenario: Plan approval is not a bypass

- **WHEN** an assistant finishes planning and the plan is approved
- **THEN** the rule as stated in the global rules requires the work to become a backlog item before
  the first edit, because approving a plan approves the plan and not the skipping of the rite

#### Scenario: The enforcement artifact persists nothing

- **WHEN** the shipped hook runs
- **THEN** it reads the prompt payload, matches, prints and exits, writing no state outside the
  repository and requiring no credentials

#### Scenario: The shipped hook carries a self-test and a malformed payload is ignored

- **WHEN** the hook is run with `--selftest`
- **THEN** it prints one OK/FAILED line per fixed decision plus a summary line and exits non-zero
  when any decision regressed, and the repository's CI runs that mode as a blocking step
- **AND** the case list includes a diagnostic question containing a change word as a case that
  fires, citing the decision that accepted the false positive
- **AND** when the payload on stdin is a JSON array, a JSON string or empty, the hook exits zero
  with no output and no traceback
- **AND** the case list includes a subdirectory of a repository whose root runs the workflow, a
  subdirectory that runs it below a root that does not, a workspace root with and without a child
  that runs it, and a repository whose marker is a file

#### Scenario: A workspace root names the repositories that run the spec rite

- **WHEN** the prompt matches a code-change signal and the working directory is outside any
  repository, does not carry the spec-driven workflow's directory itself, has repositories as its
  direct subdirectories, and at least one of them carries that directory at its root
- **THEN** the reminder carries one spec sentence naming each such repository and none that lacks the
  workflow
- **AND** the same prompt at a workspace root that does not carry the workflow's directory itself,
  where no child runs the workflow, produces the reminder without the spec sentence, as before

#### Scenario: A linked work tree or a submodule is a repository root

- **WHEN** the working directory sits below a directory whose repository marker is a file rather
  than a directory, and that directory carries the spec-driven workflow's directory
- **THEN** the reminder carries the spec sentence, found without calling the version-control tool

#### Scenario: The workflow outside any repository keeps its sentence

- **WHEN** the working directory is outside any repository and carries the spec-driven workflow's
  directory itself
- **THEN** the reminder carries the spec sentence, exactly as it did before the artifact looked for
  repository roots

#### Scenario: A hidden clone is not a child of the workspace

- **WHEN** a workspace root holds a hidden directory and a visible one, both repositories that run the
  spec-driven workflow
- **THEN** the reminder names only the visible one
- **AND** with the working directory inside the hidden repository, the reminder carries the spec sentence

### Requirement: The code-locale rite closes the turn, not only the write

The catalog SHALL ship an enforcement artifact that measures the locale rule on the **result** of a
turn — the repository's uncommitted diff — and not only on the tool that wrote it. A write that
reaches the disk outside the harness's edit tools (a shell heredoc, `sed`, a script) is never seen by
the write-time artifact, so the rite that covers only the write SHALL NOT be treated as covering the
turn.

The artifact SHALL run on the harness event that ends a turn, SHALL read the working directory from
the payload, and SHALL measure the repositories the work belongs to: the git work tree that directory
is inside, or — when it is outside any work tree and its direct subdirectories are work trees, a
workspace root — each of those children, a subdirectory whose name starts with `.` never counting as
one. For each, it SHALL build the uncommitted diff — tracked
files against the current commit, plus every untracked file the repository does not ignore, each as
an added file — and measure it with the shipped identifier-locale check in its diff mode, honouring
that repository's own allowlist and the check's own exclusions. It SHALL measure only what the turn
left uncommitted: history and untouched lines never enter.

At a workspace root, the findings of every child SHALL reach one reason, each path prefixed with the
child's directory, while the line the reason prints as the allowlist exit for a file name SHALL stay
the one that silences it in that child's own allowlist — an exit that does not work when followed
produces the blind second attempt the write-time artifact already guards against. The declared line
cap SHALL be shared by all the children, and the time the artifact spends measuring SHALL have a
bound it declares, below the timeout of the wiring it documents; a child that the cap or the time
bound leaves unmeasured — never reached, or interrupted partway through its diff — SHALL be named as
not measured, with the same semantics as a capped diff. A child whose version-control call fails, or
does not answer within its own per-call timeout while the time bound still runs, SHALL be skipped
without blocking, the rule that already holds for a single repository.

When the diff carries a gating finding and the payload does not mark the block as already in
progress, the artifact SHALL prevent the turn from ending, through the field the installed harness
reads for that event — established against the installed version, never assumed — and its reason
SHALL list every finding and the legitimate exits (an inline waiver with a reason, the repository
allowlist, the session-wide informative mode). When the payload marks the block as already in
progress, the artifact SHALL NOT block again: it SHALL report what remains as a message and let the
turn end, because the second turn is the last chance and never a loop.

The artifact SHALL build the diff in a shape that does not depend on the user's git configuration:
no external diff driver or text conversion, unquoted non-ASCII paths, fixed `a/` and `b/` prefixes,
no colour — so that a setting in `~/.gitconfig` can neither silence the gate nor make it report a
path that does not exist. Untracked files the check itself calls vendored, and empty or binary
files, SHALL be skipped before git is asked, so they consume neither the measuring budget nor a
process each.

Measuring SHALL NOT write to the measured repository: its index keeps its content and its modification
time, and no lock file is created there, so a version-control call the artifact kills at its timeout
leaves nothing that blocks the user's next command.

The artifact SHALL be silent — no output, exit zero — where the working directory is outside any
git work tree and none of its direct subdirectories is one, on an empty diff, on advisory-only
findings, in the informative mode, and on a payload it cannot read. Where it measures, it SHALL
finish within the time bound it declares rather than within a fixed second, because the cost of one
clean repository depends on the filesystem it sits on: on a 9p-mounted filesystem it was measured
both under and above one second.
It SHALL cap the diff it measures at a declared number of lines and SHALL say so when the cap was
reached, never truncating in silence: in its reason when the measured part has a finding, and as a
block of its own — once, then a message on the Stop that follows — when the measured part is clean,
because an unmeasured tail is not a clean result. It SHALL carry a self-test exercised by the
repository's CI, exercised also under a git configuration that alters the diff's shape, and SHALL
declare what escapes it: a file committed inside the same turn, another repository when the working
directory is already inside one, a repository more than one level below a workspace root, and the
event's different name inside a subagent.

Where the root of a measured work tree carries the prose declaration, the artifact SHALL measure that
work tree's diff with the shipped prose detector as well: a comment or docstring with strong evidence
of the wrong language blocks the end of the turn alongside any identifier finding, in one reason; a
Markdown paragraph in the wrong language reaches the assistant as a message and never blocks; and a
declaration the detector cannot read is named in a message rather than silencing the direction.
Without the declaration the artifact SHALL measure prose nowhere, and a child of a workspace is
judged by its own declaration, never by another child's.

#### Scenario: A heredoc-written Portuguese file blocks the end of the turn

- **WHEN** a turn wrote `servico_cliente.py` with `def buscar_cliente(id_usuario)` through a shell
  heredoc, so no write-time hook ran, and the turn ends with the file uncommitted
- **THEN** the artifact answers with the block decision the installed harness reads for that event,
  and the reason names the path, the identifiers, and the three exits

#### Scenario: Once renamed, the turn ends

- **WHEN** the same file has been renamed and its identifiers translated (or waived with a stated
  reason) and the turn ends again
- **THEN** the artifact produces no output and the turn ends

#### Scenario: An active block is not repeated

- **WHEN** the payload carries `stop_hook_active: true` and the diff still has a gating finding
- **THEN** the artifact does not block; it emits a message listing what remains and exits zero

#### Scenario: Outside a git work tree the artifact is silent

- **WHEN** the working directory in the payload is not inside a git repository and none of its
  direct subdirectories is one
- **THEN** the artifact produces no output and exits zero

#### Scenario: The informative mode silences the gate

- **WHEN** the session runs with the informative mode set and the diff has a gating finding
- **THEN** the artifact produces no output and exits zero, because the mode is the user's to set

#### Scenario: A diff over the declared cap says so

- **WHEN** the uncommitted diff has more lines than the declared cap and a gating finding within it
- **THEN** the reason states that the diff was truncated at the cap and that the rest was not
  measured, so the truncation is never silent

#### Scenario: A clean measured part over the cap is not a clean result

- **WHEN** the uncommitted diff has more lines than the declared cap and the part within the cap has
  no gating finding — clean or generated content that sorts ahead of a Portuguese file, for instance
- **THEN** the artifact still blocks the end of the turn once, its reason says the tail was not
  measured and how to measure it, and on the Stop that follows it reports as a message and lets the
  turn end

#### Scenario: The user's git configuration does not change what is measured

- **WHEN** `~/.gitconfig` sets an external diff driver, mnemonic prefixes or the default path quoting,
  and the turn edited a tracked file or wrote an untracked file whose name carries a non-ASCII letter
- **THEN** the artifact blocks as it would under a blank configuration, and the reason names the
  repository-relative path exactly as it is on disk

#### Scenario: A heredoc-written English comment blocks the turn in a repository declaring Portuguese prose

- **WHEN** the work tree root carries `.code-locale` with `prose: pt-BR`, a turn wrote a Python file
  whose comment reads as English through a shell heredoc, and the turn ends with the file
  uncommitted
- **THEN** the artifact blocks the end of the turn and the reason names the path, the line, the
  fragment and the exits; with the same comment in Portuguese, or waived on the line above, the
  turn ends in silence

#### Scenario: A Markdown paragraph in the wrong language is a message, not a block

- **WHEN** the same repository has an uncommitted `.md` file whose paragraph reads as English and
  no gating finding
- **THEN** the artifact emits a message naming the paragraph as advisory, does not block, and the
  turn ends

#### Scenario: Without a declaration the Stop gate measures no prose

- **WHEN** the work tree root carries no `.code-locale` and the uncommitted diff adds an English
  comment
- **THEN** the artifact produces no prose finding and decides exactly as it did before

#### Scenario: A workspace root measures each child repository

- **WHEN** the working directory is a workspace root and a child repository ends the turn with
  `servico_cliente.py` holding `def buscar_cliente(id_usuario)`, untracked
- **THEN** the artifact blocks the end of the turn and the reason names the file as
  `<child>/servico_cliente.py`, with its identifiers and the exits

#### Scenario: The allowlist line a workspace reason prints works when followed

- **WHEN** a child of a workspace root holds an uncommitted file whose only finding is its Portuguese
  name, and the line the reason prints as that name's allowlist exit is added to the child's own
  allowlist
- **THEN** the next Stop at the workspace root produces no output, because the printed line is
  relative to the child's root, where that allowlist is read

#### Scenario: Each child answers to its own allowlist and declaration

- **WHEN** two children of a workspace root end the turn with uncommitted changes, and only one of
  them lists the finding's name in its allowlist or declares its prose language
- **THEN** that allowlist and that declaration apply to that child alone, and the other child's
  findings are exactly what they would be with the working directory inside it

#### Scenario: Children past the shared cap or the time bound are named, never dropped

- **WHEN** the children's uncommitted diffs together exceed the declared line cap, or the time bound
  ends before every child was measured in full — before a child was reached, or partway through its
  untracked files
- **THEN** the artifact says what was not measured — in its reason when the measured part has a
  finding, and as a block of its own when it is clean, then a message on the Stop that follows —
  exactly as it does for one capped diff

#### Scenario: A killed git leaves no lock behind

- **WHEN** two or more tracked files of the measured repository have a changed modification time and the
  same content, and the artifact's git call is killed at its timeout
- **THEN** the repository has no `.git/index.lock` and its `.git/index` has the same modification time as
  before

#### Scenario: A hidden clone does not hold the turn

- **WHEN** the working directory is a workspace root, a hidden child such as `.oh-my-zsh` holds an untracked
  file with a Portuguese name, and the visible children are clean
- **THEN** the artifact produces no output, and it never names the hidden child as not measured
- **AND** with the working directory inside that hidden repository, the file is measured as in any other
