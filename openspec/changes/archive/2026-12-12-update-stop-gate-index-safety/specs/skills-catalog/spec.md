## MODIFIED Requirements

### Requirement: The code-locale rite closes the turn, not only the write

The catalog SHALL ship an enforcement artifact that measures the locale rule on the **result** of a
turn — the repository's uncommitted diff — and not only on the tool that wrote it. A write that
reaches the disk outside the harness's edit tools (a shell heredoc, `sed`, a script) is never seen by
the write-time artifact, so the rite that covers only the write SHALL NOT be treated as covering the
turn.

The artifact SHALL run on the harness event that ends a turn, SHALL read the working directory from
the payload, and SHALL measure the repositories the work belongs to: the git work tree that directory
is inside, or — when it is outside any work tree and its direct subdirectories are work trees, a
workspace root — each of those children. For each, it SHALL build the uncommitted diff — tracked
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
