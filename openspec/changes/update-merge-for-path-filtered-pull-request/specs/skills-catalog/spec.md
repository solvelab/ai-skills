## MODIFIED Requirements

### Requirement: An execution ends at the merge

While the pull request of a run of `execute-backlog` is open, the final report SHALL say that the item
is not finished, SHALL NOT offer to archive the session, and SHALL end with one question with two
answers: review and merge, or the person reviews it. When the pull request reports no checks, the
question SHALL name it and why: the repository runs no workflow on pull requests, or the path filters of
every `pull_request` workflow leave out every file the pull request changes at its head commit; any other
pull request with no checks SHALL be named as not evaluated. In a repository with a spec rite the question
SHALL say in full that the same yes also covers the merge of the pull request that archives the change.
The yes SHALL be given for that pull request and the head commit it had when asked, in that session, and
SHALL NOT be inferred from an earlier one; a commit pushed after it SHALL ask again. A pull request the run did not open SHALL
NOT be merged.

On review and merge, the calling loop SHALL read the checks, the review threads, the review decision and
the mergeable state of the pull request, and SHALL merge only when the checks passed, no thread is
unresolved, no change is requested and the state is mergeable, with the merge method of the repository
and pinned to the head commit the yes was given on. A pull request with no checks SHALL NOT count as
passed, unless the question said, before the yes, that the repository runs none, or that path filters skip
it at the head commit the yes was given on and a second read after a short wait still reports none. Any
other pull request with no checks, including one read right after a push, SHALL be reported as not clean
and SHALL NOT be merged, and the report SHALL NOT offer to merge it anyway; a merge with no checks SHALL be reported as one, with that reason. Any of the
readings failing SHALL be reported and the merge SHALL NOT run. The merge SHALL run in
the calling loop, never in a command batch nor through auto-merge. A merge the harness refuses SHALL be
reported with the command for the person, never worked around. An open pull request whose base is the
branch about to be deleted SHALL be named before the merge, and the merge SHALL wait for the person.

After a merge, by the session or by the person who says it is merged, the run SHALL perform a closing
check that reads and reports: the state of the issue, the column of its card, the release where the
repository publishes one on merge, the remote branch, and the local default branch brought up to date.
A closed issue whose card is not in the done column SHALL have the card walk the columns still ahead, one
by one, with the transition script, and each move SHALL be reported. In a repository with a spec rite, the archive of the change SHALL
be opened as a pull request of its own after the merge, and merged in the same closing with the same
checks, or reported as pending with its reason. Only a closing check in which every reading is in place
SHALL let the report say that the item is finished and that the session can be archived. A state the
closing check allows SHALL count as a reading in place: the remote branch left after the merge, and the
local default branch not brought up to date, with the reason; each SHALL be named with the command that
settles it, and SHALL NOT hold back the report that the item is finished. The run SHALL NOT delete a
branch.

On a part of a split set, the question SHALL offer the merge of that part, and the closing check SHALL
name the part that the merge left free, or that the set is done.

#### Scenario: An open pull request ends with the merge question

- **WHEN** a run opened its pull request and the card is in the review column
- **THEN** the report says the item is not finished and ends with the question offering review and merge or the person's own review
- **AND** it does not say the item is finished nor that the session can be archived

#### Scenario: A pull request that path filters skip is merged on the yes

- **WHEN** a pull request reports no checks, and the `paths` or `paths-ignore` filters of every `pull_request` workflow of its repository leave out every file it changes
- **THEN** the merge question names it with that reason
- **AND** on review and merge, with every other reading clean and a second read after a short wait still reporting no checks, the pull request is merged pinned to the head commit the question was asked on

#### Scenario: No checks right after a push do not merge

- **WHEN** the person answers review and merge on a pull request whose changed files match the path filters of a `pull_request` workflow, and it reports no checks
- **THEN** the report names the missing checks as what blocks and no merge runs

#### Scenario: A failing check stops the merge

- **WHEN** the person answers review and merge and one check failed, a review thread is unresolved or the state is not mergeable
- **THEN** the report names what blocks and no merge runs

#### Scenario: The person reviews it

- **WHEN** the person answers that they review it, and later says it is merged
- **THEN** no merge runs in the meantime, and the closing check runs once the person says it is merged

#### Scenario: A card left in review after the issue closed

- **WHEN** the closing check finds the issue closed and the card in the review column
- **THEN** the card is moved to the done column with the transition script and the report says so

#### Scenario: The spec change is archived in the same closing

- **WHEN** the merged pull request delivered an active spec change
- **THEN** the archive of the change is opened as its own pull request and merged with the same checks, or reported as pending with the reason

#### Scenario: A commit after the yes asks again

- **WHEN** the person answered review and merge and a fix was pushed before the merge
- **THEN** no merge runs on the new head commit until the person answers the question again

#### Scenario: The item is finished only after the closing check

- **WHEN** the release of a repository that publishes on merge failed
- **THEN** the report names the failed release and does not say the item is finished

#### Scenario: A branch left after the merge does not hold back the finish

- **WHEN** the person merged the pull request without deleting its branch, and the local default branch is not checked out where the run can update it
- **THEN** the closing check names the remote branch as left and the local default branch as not updated, each with the command that settles it
- **AND** no branch is deleted by the run, and the report says the item is finished when every other reading is in place
