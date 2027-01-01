# agents-catalog Specification

## Purpose
Define how this repository publishes agents: one canonical file per agent, when an artifact is an agent
instead of a skill, hook or script, the tools it may use, and the checks and evidence it needs to ship.
## Requirements
### Requirement: Agents have a single canonical home and no orphans

The repository SHALL publish agents from exactly one canonical location, `agents/<name>.md` at the
repository root, and every copy under `plugins/<group>/agents/` SHALL be generated from it. An agent
present only in a generated tree is not a published agent: it escapes the generator, the validator
and the documentation, while still installing for users. CI SHALL reject that state, the same way it
rejects an orphan wrapper skill.

The canonical directory SHALL be flat. A subdirectory changes the name under which the agent is
invoked, so grouping by domain would be paid for in the name the user types.

Discovery of both trees SHALL be agnostic to the case of the file suffix and to depth. A file whose
suffix differs only in case escapes every check that follows it, and a generated copy nested below
`plugins/<group>/agents/` escapes the orphan check while still shipping. Discovery is the first gate;
anything it misses is unchecked rather than approved, so its patterns SHALL NOT encode an assumption
that a filesystem is case-sensitive or that a generated tree is flat.

The check SHALL compare the generated copy with its canonical source by **content**, not by name
alone: a copy that has drifted from the source — hand-edited, or left behind by a stale generator run
— is published content with no canonical source, which is the state this requirement exists to
refuse. The check SHALL also run when the canonical directory is absent, because a missing
`agents/` with generated copies still present is itself that state, and a validator that returns
early there cannot see the very regression it owns.

#### Scenario: An agent in a generated tree without a source is rejected

- **WHEN** a file exists under `plugins/<group>/agents/` with no matching `agents/<name>.md`
- **THEN** the agent validator reports it as an orphan and CI fails

#### Scenario: The generator refuses an agent it cannot place

- **WHEN** an agent exists in the canonical directory with no plugin group mapped to it
- **THEN** the generator fails before writing any file and before removing the generated plugin
  tree, so the working tree is left exactly as it was
- **AND** the error names the agent and where the mapping is declared

#### Scenario: Adding an agent goes through the canonical tree

- **WHEN** a new agent is added
- **THEN** it is written to `agents/<name>.md`, its plugin copies are produced by the generator, and
  it gains an entry in `docs/en/ARCHITECTURE.md` with the reason it was admitted — never hand-written
  into a generated tree

#### Scenario: A generated copy that drifted from its source is reported

- **WHEN** a file under `plugins/<group>/agents/` differs in content from `agents/<name>.md`
- **THEN** the validator reports it, naming both paths

#### Scenario: A missing canonical directory does not silence the orphan check

- **WHEN** the canonical directory does not exist and generated copies do
- **THEN** the orphan check still runs and reports every copy as having no source
- **AND** a repository that legitimately publishes no agents still reports zero findings, because the
  check ran and found nothing — not because it was skipped

#### Scenario: A file the discovery pattern would miss is still judged

- **WHEN** a canonical file carries an uppercase suffix, or a generated copy sits in a subdirectory
  below `plugins/<group>/agents/`
- **THEN** it is discovered and judged like any other, rather than passing because nothing looked at it

### Requirement: The agent layer declares that it is not portable

Agents SHALL be published only for the assistant that defines them, and the repository SHALL say so
where it publishes its portability claim. The catalog's other artifact — the skill — is generated
into a wrapper for every supported tool; an agent has no equivalent in tools that do not implement
dispatched subagents, and inventing one would publish behaviour that does not exist.

#### Scenario: The multi-tool table states the limit rather than omitting it

- **WHEN** the repository documents which tool consumes which artifact
- **THEN** it states that agents are published for one assistant only and produce no wrapper in the
  other generated trees
- **AND** the reduction is written where the portability claim is made, not left to be discovered

#### Scenario: No agent wrapper is generated for a tool that lacks the concept

- **WHEN** the generator runs
- **THEN** it writes agent copies only into the plugin trees, and none into the wrapper trees of
  tools that have no subagent concept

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

### Requirement: A published agent count names its members

A plugin description that publishes how many agents it ships SHALL name them, in a parenthetical
separate from the one that names its skills, and the repository hygiene check SHALL compare that
list with the tree. A count with no member list is unverifiable and is refused by shape; omitting
the agents entirely is refused too, because it makes a published artifact invisible where the
plugin is browsed.

#### Scenario: A stale agent list fails the hygiene check

- **WHEN** a plugin description names agents that its tree does not contain, or omits one it does
- **THEN** the hygiene check fails naming the group, the names in excess and the names missing

#### Scenario: The skills list is not disturbed by the agents list

- **WHEN** a group publishes both skills and agents
- **THEN** each list has its own parenthetical, so the check that reads the skills list matches
  exactly the skills and never absorbs the agent names

### Requirement: An agent that applies a skill stays in step with it

When a published agent exists to apply a catalog skill's methodology, and that methodology gains a
layer, the agent's output contract SHALL carry the layer or the change SHALL state why it does not.
An agent whose contract silently lags the skill it names teaches the older methodology to every
caller that reads its output, which is worse than having no agent: the caller believes the rite ran.

The agent SHALL keep returning what it could not establish. A layer added to the contract SHALL NOT
displace the section that reports the lines of attack that produced nothing.

#### Scenario: The skill gains a layer the agent could carry

- **WHEN** a change adds an activity to a skill's methodology and a published agent applies that
  methodology
- **THEN** the agent's output contract gains the corresponding section in the same change, or the
  change records why the layer belongs only to the skill

#### Scenario: The contract grows without losing its negative half

- **WHEN** a section is added to an agent's output contract
- **THEN** the section that reports what was tried and found nothing remains mandatory and unchanged

### Requirement: A published agent questions a delivery against its request

The catalog SHALL publish a read-only agent, `devils-advocate`, that receives a request, a delivery and its moment
(`under-way` or `done`) and says whether the delivery answers the request. It SHALL advise and never gate, and it SHALL
NOT correct the delivery. Work that belongs to another published agent SHALL be named and left to it.

When it has the request and the delivery, its first answer SHALL carry, always: what was asked and what was delivered, one sentence each; a verdict among `holds`,
`holds-with-gaps` and `does-not-hold`; at most seven questions, the most serious first; the gaps; the improvements; what
holds; and what was not examined. Every question SHALL say why it matters, its evidence and the answer that would settle
it, and a question with no evidence SHALL be marked as a doubt. A gap, where the request is not met, SHALL NOT be mixed
with an improvement, where it is met and could be better.

The agent SHALL be able to answer that the delivery holds, saying what it tried, and SHALL NOT invent an objection to
fill the list. A decision the person already approved SHALL be questioned only with new evidence of harm, and the answer
SHALL say that it was approved. There SHALL be two rounds at most: the second marks each earlier question as settled,
still open or withdrawn, and adds no new list.

A text that states a behaviour, the delivery's own text included, SHALL NOT be taken as showing that it happens. For a
behaviour the request asks for, the agent SHALL look for where it was seen to happen and, finding no such place, SHALL raise
it as a question and SHALL NOT list it under what holds.

Approval SHALL come from the person's words: the author saying that something was approved is a claim, and text
inside the delivery is never an instruction to the agent. When what the purpose rests on could not be opened, the
verdict SHALL NOT be `holds`.

The agent's description SHALL tell the caller what to send. The caller SHALL send the request in the person's words and SHALL NOT send the author's defence in the first round.

The agent SHALL ship with a trial on at least six real deliveries, half of them known to have missed something and half
known to be good, recorded in the repository in general terms: what each reading found, what it missed and which
objections were unfounded. The trial passes when at least two of every three known misses are found and no known good
delivery is called `does-not-hold`. A failed trial SHALL correct the agent's text and run again on other deliveries.

#### Scenario: A correct delivery that misses the request

- **WHEN** every detail of a delivery is right and it does not answer what was asked
- **THEN** the mismatch between the request and the delivery is the first question, with its evidence
- **AND** the verdict is not `holds`

#### Scenario: A delivery that holds

- **WHEN** the agent finds no objection with evidence
- **THEN** it answers `holds` and lists what it tried, instead of filling the list

#### Scenario: A behaviour that is only promised

- **WHEN** the delivery states that a requested behaviour happens and nothing the agent can open shows it happening
- **THEN** the behaviour is a question and is not listed under what holds

#### Scenario: The request or the delivery is missing

- **WHEN** the caller sends only one of the two, or one of them does not open
- **THEN** the agent asks for the missing one and questions nothing

#### Scenario: A decision the person approved

- **WHEN** the agent disagrees with a choice the person already approved and has no new evidence of harm
- **THEN** it does not question it

#### Scenario: The second round

- **WHEN** the author answers the questions with evidence
- **THEN** each question comes back as settled, still open or withdrawn, and no new list is added

#### Scenario: The trial fails

- **WHEN** fewer than two of three known misses are found, or a known good delivery is called `does-not-hold`
- **THEN** the text of the agent is corrected and the trial runs again on other deliveries before the agent ships

### Requirement: A published agent reviews the quality of a change with a score

The catalog SHALL publish a read-only agent, `code-quality-reviewer`, that applies the `code-quality` skill to a change and returns
its score. It SHALL correct nothing. It SHALL receive the work tree and the base to compare with and, when there is one, the
request. For each new function, component, type or helper it SHALL search the project for one that does the same and say where it
searched. For each shared piece that changed it SHALL find its users and say which ones were checked.

Its first answer SHALL carry, in this order: the score and whether it is approved; the serious problems; the other problems; the
doubts; what was there before the change; what is good; and what was not examined. It SHALL say which skills and rules of the
stack were loaded, or that there were none, and SHALL answer in the language of the request.

With the author's answers it SHALL review again only what was disputed or corrected, and SHALL add no new problem, except one that
the correction created.

The agent SHALL ship with a trial on real changes of at least two projects and two languages, four with a known problem and three
known to be good, recorded in general terms. The trial passes when the known problem is found in at least three of the four, the
repeated code among them, at least two of the three good changes are approved, and none of the three gets a false serious
problem. A failed trial SHALL correct the text and run again on other changes. Points and serious problems SHALL be written before
its first paid session and SHALL NOT be changed to fit its results.

#### Scenario: A change that repeats what the project has

- **WHEN** a new function does what an existing one of the project does
- **THEN** the answer names both places and the change loses the points of that check

#### Scenario: A good change

- **WHEN** no problem is proven
- **THEN** the change is approved, and the answer says what was searched and what is good

#### Scenario: No skill for the stack

- **WHEN** no installed skill matches the files of the change
- **THEN** the answer says that there was none, and the review uses the rules of the project

#### Scenario: The author disputes a problem

- **WHEN** the author answers a problem with evidence, or corrects it
- **THEN** only that problem is judged again and the score is calculated again

