## ADDED Requirements

### Requirement: Code quality review has a canonical home

The catalog SHALL publish one skill, `code-quality`, that owns the list of checks applied to the code a change leaves behind, the
points of each check, the closed list of serious problems and the minimum for approval. It SHALL link to `lean-code` for reuse and
size and to `bug-hunter` for attacks, instead of repeating them. Rules of a stack SHALL come from the skills of that stack and
from the project, and the project SHALL win when they disagree.

The checks SHALL be in five groups: `reuse`, `callers`, `size`, `conventions` and `safety`. Each check SHALL end in exactly one of
`met`, `not-met`, `not-applicable` and `not-examined`. A `not-met` SHALL carry the file and line, what is wrong and what to do
instead and, when the project already had it, the path of what exists.

The score SHALL be calculated by a script from those answers and never chosen by the model. The same answers SHALL give the same
score. A problem without proof SHALL take no points and SHALL be listed as a doubt. A problem that was there before the change
SHALL take no points, except an old line that only fails because of the change, which is a problem of the change. Approved SHALL mean a score of 90 or more and no proven serious problem. A check that was not examined SHALL
be shown beside the score, and a group where nobody looked at any check that applies SHALL leave
the change without a score. A proven serious problem SHALL still be shown as not approved. Input the script does not know SHALL be refused.
A check looked at only in part SHALL be shown beside the score, and a check that does not apply SHALL be listed with its reason.

The script SHALL ship with a self-test that runs in the pipeline and covers the minimum at 89, 90 and 91.

#### Scenario: A serious problem with a high score

- **WHEN** a change loses few points and one of its proven problems is in the closed list
- **THEN** it is not approved, whatever the score

#### Scenario: A problem without proof

- **WHEN** a problem has no file and line, or names a file that is not in the tree
- **THEN** it is listed as a doubt and takes no points

#### Scenario: A whole group was not examined

- **WHEN** every check of a group that applies is `not-examined`
- **THEN** there is no score, and the answer says which group and why

#### Scenario: A check looked at only in part

- **WHEN** some users of what changed live where the reviewer cannot look
- **THEN** the line of the score names that check, and the answer says what was not seen

#### Scenario: A misspelled key

- **WHEN** the answers carry a key the script does not know
- **THEN** there is no result, and the error names the key

#### Scenario: The same answers twice

- **WHEN** the script reads the same answers again
- **THEN** the score, the lost points and the approval are the same

#### Scenario: An old line that the change makes fail

- **WHEN** a line the change did not touch starts to fail because of what the change does
- **THEN** it is a problem of the change, and not one that was there before
