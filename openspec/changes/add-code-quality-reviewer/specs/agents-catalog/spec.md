## ADDED Requirements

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
