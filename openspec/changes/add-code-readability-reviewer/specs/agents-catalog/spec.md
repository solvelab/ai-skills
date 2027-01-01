## ADDED Requirements

### Requirement: A published agent says whether a person can read the change

The catalog SHALL publish a read-only agent, `code-readability-reviewer`, that says whether a developer who knows the language, and not
the project, can find the right place in the code a change leaves behind and change it. It SHALL apply the list of obstacles of the
`code-quality` skill and SHALL correct nothing.

It SHALL receive the work tree, the changed files with their line ranges and the base, and SHALL ask for what is missing and stop. It
SHALL NOT read the request, the history of the repository or the documents that describe the change. When any of them reaches it, sent by the caller or
copied in by the harness, such as the person's words, the titles of recent commits or the rules of the session, it SHALL NOT use them and SHALL say so.

A reading SHALL take two messages to the same agent. In the first it receives the piece, and SHALL open no body, comment, old version or diff: from the folders, the
file names and the definition lines it SHALL write what it expects from each file and each definition, and where it would make one or two simple changes, and stop. The second message releases the
code, and only after it the agent SHALL read the code and compare. It SHALL open the old version last, and only to tell what the change caused from what was there. The
skill SHALL say how a caller sends the two messages, and that without the second one nobody read the change.

Its answer to the second message SHALL start with `READABLE: yes`, `READABLE: no` or `READABLE: none`. `none` SHALL be only for what could not be read, with
the reason. `no` SHALL carry at least one blocking obstacle, with the file and line, what a reader would think, what the code really does, the simple change that
would go wrong, and what to do instead. An obstacle that only slows the reader down, and what was already hard to read before the
change, SHALL be listed apart and SHALL NOT change the answer. Old code that the change made misleading SHALL count as part of the change. An
obstacle without file and line, or that is only taste, SHALL NOT be listed.

The answer SHALL also carry the explanation of the changed code in plain words and in the language of whoever asked, the simple changes with every
file that had to be opened, and how many names and places were predicted, with the predictions that were wrong.

With the author's answers it SHALL judge again only what was corrected or disputed, and SHALL add no new obstacle, except one that the
correction created.

The agent SHALL ship with a trial on eight invented changes, made of four pairs with the same behaviour, one clear and one with a planted obstacle, and on four pieces of real code, from two projects and two
languages, that it did not read before. The answers of the invented ones SHALL be fixed beforehand, and the real ones SHALL be answered by three cold readers that are models, by majority. The trial passes when at least seven of the
eight invented and three of the four real ones are right, when at most one `no` is missed and at most one `yes` gets a wrong `no` over the twelve, and when it points to a right place in more than half of the `no` it shares with the
answers of the real pieces, when there is any. The list of obstacles, the cases, the answers and the rule SHALL be committed before the sessions they decide and SHALL NOT be changed to fit the results. A reading whose record shows the code opened before the
predictions SHALL count as wrong. Every place that gives the result SHALL say that no person measured the agent. An agent that does not pass SHALL NOT be published.

#### Scenario: The code is asked for too early

- **WHEN** the first message asks for the whole reading, or already says that the code is released
- **THEN** the answer has only the predictions, and no file of the change was opened

#### Scenario: A name that hides a second job

- **WHEN** a function of the change does something its name does not say, and a simple change would be made wrong because of it
- **THEN** the answer is `READABLE: no`, with the line, what a reader would think, what the code does and what to do instead

#### Scenario: Code that only takes longer to read

- **WHEN** every obstacle found slows the reader down and no simple change would go wrong
- **THEN** the answer is `READABLE: yes`, and the obstacles are listed apart

#### Scenario: The caller sends the request

- **WHEN** the message carries the request or an explanation from the author
- **THEN** the agent does not use it and the answer says so

#### Scenario: The harness copies in what the person asked

- **WHEN** the agent is dispatched from a session and the harness adds the person's words or the recent commits to its context
- **THEN** its predictions still come only from the names and the places, a misleading name stays an obstacle even when that text explains it, and the answer
  says that the text arrived and was not used

#### Scenario: It was already hard to read

- **WHEN** an obstacle was there before the change and the change did not make it worse
- **THEN** it is listed apart and does not change the answer

#### Scenario: An old name that the change made false

- **WHEN** the change gives a function a second job and keeps its name
- **THEN** the obstacle counts as part of the change

#### Scenario: The author answers an obstacle

- **WHEN** the author corrects one obstacle and disputes another
- **THEN** only those two are judged again, and no new list is added
