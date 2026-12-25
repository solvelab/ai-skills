## ADDED Requirements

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

## MODIFIED Requirements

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
