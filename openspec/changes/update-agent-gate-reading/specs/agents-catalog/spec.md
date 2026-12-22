## MODIFIED Requirements

### Requirement: A published agent declares its admission and its privilege

Every `agents/<name>.md` SHALL carry the frontmatter its harness requires — an identifier equal to
the file name, a description naming the conditions that route work to it, the model, and the colour —
and SHALL declare `tools` explicitly. Omitting `tools` grants every tool, so the declaration is the
difference between a stated privilege and an unstated one.

A required field declared with no value SHALL be treated as absent. A key present and null satisfies
a membership test while stating nothing, and `tools` declared null is equivalent at run time to
omitting it — the case the privilege rule above exists to refuse. A declared tool name SHALL carry a
non-blank value for the same reason: a name made only of spaces is a privilege stated in form and
absent in substance. A frontmatter block closed on the line right after it opens is empty: it SHALL be
read as empty and refused, and the search for its end SHALL NOT go on to a later delimiter and read the
body as fields.

The gate SHALL NOT end by unhandled exception on malformed input. A directory carrying the file
suffix, a file that cannot be decoded, a dangling symlink, an unencodable character in a field, an
anchor or alias in the frontmatter, **a field whose value is a collection where a scalar is
required, a payload whose nesting exhausts the parser, and a value the parser recognises and cannot
build, such as an impossible date,** SHALL each become a reported finding that
names the path, and the remaining agents SHALL still be checked. A gate that crashes on the first bad
input reports nothing about the inputs after it. Guarding a value SHALL be done by checking its shape
before the test that cannot survive it, never by wrapping that test in a handler that would turn the
crash into a silent pass for the field the check owns. Reading the frontmatter is the one place where
any exception becomes a finding, because the parser raises more kinds of error than its own; that
handler SHALL cover the reading and nothing else, and the finding SHALL carry the type and the message
of the exception. An anchor SHALL be refused whether or not an alias refers to it.

Where a defect of this kind is fixed in one gate, every sibling gate in the repository that parses
the same input with the same construct SHALL be fixed in the same change. A gate hardened alone
leaves the identical input fatal one file over.

The body SHALL carry a section naming the situations that invoke the agent, and SHALL state the
output contract: the shape the caller receives and what the agent must not return. That section
SHALL be recognised only where a Markdown renderer would render it as a heading: two to six hashes,
indented by at most three spaces, followed on the same line by a space or tab and the heading text,
with or without a closing run of hashes separated from the text, outside any fenced code block. A
fence SHALL end at a run of the same character at least as long as the one that opened it, at the end
of the list item that holds it, or at the end of the file, and indentation SHALL count from that list
item. Forms that need a Markdown parser to be told apart, an HTML block among them, are not judged, and
the gate SHALL name them in its own header. An agent whose work would produce a
file SHALL return what to write rather than write it, unless writing inside the isolated context is
the work being bought.

Every published agent SHALL carry, in the repository, the written reason it passes the three
admission tests of the delegation doctrine. An agent admitted by symmetry with an existing artifact,
rather than by those tests, is a defect.

The self-test that gates this validator SHALL carry, for every limit the gate enforces, a case on
each side of the limit and one at the value itself. A suite that proves only that a limit fires
leaves the limit's position unmeasured, so moving the constant breaks nothing and the check is
covered on paper and untested in fact.

The self-test SHALL be able to assert **which finding** a case produced, not only which check owns
it, and SHALL do so wherever a check can produce more than one message. A check with several
messages that is proved only by its id cannot distinguish two paths through it, and a defect that
moves a case from one message to the other passes unnoticed.

An acceptance in that self-test SHALL be proved by the **absence of a finding**, not by the exit code
alone. A gate that exits successfully while reporting something is the case an exit-code assertion
cannot see, and it is the case an accepting block exists to rule out. A failed acceptance SHALL name
the check that fired, so the failure is readable without re-running it by hand.
#### Scenario: An agent without a declared tool set fails the gate

- **WHEN** an agent omits `tools`, or names a write tool while its contract says it returns what to
  write
- **THEN** the validator fails naming the agent and the field

#### Scenario: An agent that does not say when to invoke it fails the gate

- **WHEN** the body carries no section naming the situations that invoke the agent
- **THEN** the validator fails, because a description alone routes without telling the agent what
  the caller expected

#### Scenario: The validator is itself gated

- **WHEN** the agent validator ships
- **THEN** a self-test proves each of its rules fails a violating agent and passes a conforming one,
  so the gate is not trusted on its own word

#### Scenario: A required field present but null fails the gate

- **WHEN** an agent declares a required field with no value, or an explicit null
- **THEN** the validator reports it as missing, and every check that field feeds still runs

#### Scenario: Malformed input is reported, not fatal

- **WHEN** the canonical directory contains a directory named like an agent file, a file that cannot
  be decoded, or a dangling symlink
- **THEN** each is reported as a finding naming the path, the remaining agents are still checked, and
  the run still exits non-zero

#### Scenario: A value of the wrong shape does not end the run

- **WHEN** a scalar field is declared as a sequence or a mapping, or a value nests deeply enough to
  exhaust the parser
- **THEN** it is reported as a finding naming the path and the field, and an agent placed after it is
  still checked

#### Scenario: A value the parser cannot build is a finding of its own file

- **WHEN** one agent among several declares a value shaped like a date that does not exist
- **THEN** the validator reports it for that agent, with the type and the message of the error, and every
  other agent is still checked and reported
- **AND** the same holds for a `name` that is a number too long to print, which is reported by its type

#### Scenario: An anchor with no alias is refused

- **WHEN** a frontmatter value declares an anchor and nothing refers to it
- **THEN** the validator reports it, naming the anchor

#### Scenario: An empty frontmatter does not borrow the body

- **WHEN** the closing delimiter is on the second line and the fields come after it
- **THEN** the validator reports the frontmatter, rather than reading the fields up to the next delimiter

#### Scenario: A heading that is not rendered as one does not satisfy the body rule

- **WHEN** the invocation section's hashes stand alone on their line, there are seven or more of them, or
  the only such heading lies inside a fenced code block, one that nothing closes included
- **THEN** the validator reports the section as missing

#### Scenario: A heading Markdown accepts is accepted

- **WHEN** the invocation heading is indented by one to three spaces, carries closing hashes, or comes
  after a fenced block that sits inside a list
- **THEN** the validator reports nothing about it

#### Scenario: The sibling gate survives the same input

- **WHEN** a skill's frontmatter carries the value that used to end the agent validator
- **THEN** the skill validator reports it for that skill and still checks the others, fixed in the same change

#### Scenario: A limit is proved at its own value

- **WHEN** the gate enforces a minimum or a maximum
- **THEN** the self-test carries an accepted case at the limit, a rejected case one past it, and an
  accepted case one inside it, so a changed constant fails a test

#### Scenario: Two paths through one check are told apart

- **WHEN** a check can report more than one message and a case exists for each path
- **THEN** the self-test asserts the message the case expects, in addition to the check id, so a
  defect that swaps one path for the other fails a case

#### Scenario: An acceptance is proved by silence

- **WHEN** a self-test case exists to show that a conforming input produces no finding
- **THEN** it asserts that the validator reported none, not merely that it exited successfully
- **AND** when it fails, the message names the check that fired
