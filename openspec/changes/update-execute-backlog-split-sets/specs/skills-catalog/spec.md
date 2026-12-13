## ADDED Requirements

### Requirement: A split set is executed part by part

The `execute-backlog` skill SHALL read the parent and the sub-issues of the issue together with its blockers.
For an issue with neither, the skill SHALL show nothing about sets.

On an issue that has sub-issues, the skill SHALL list every part with its state, propose the next one and wait
for the answer. The next part SHALL be the first open one with no open blocker that nobody started, by priority
and then by the order in the parent; the other free parts SHALL be named. A part already under way SHALL be
shown as such and not proposed as the next. An open part with parts of its own SHALL be judged by them and by its own blockers, not by its card.
With no free part, the run SHALL stop and name what each open part waits for. Parts or blockers the account
cannot see SHALL be reported: a part with a hidden open blocker is not free, and with hidden parts no part is the last.
One run SHALL execute one part, and its report SHALL name the part that comes next, or say that the set is done.

The parent's card SHALL move to the ready and the in-progress columns together with the first part that starts,
whether the run began on the parent or on the part, and SHALL never be ahead of its parts.

On the last open part, the skill SHALL check the parent's acceptance criteria and tick the proven ones. The pull
request SHALL close the parent only when every other part is closed, with no open part of its own, and every criterion
of the parent is proven; otherwise the parent stays open and the report says what is missing. With every part closed, none with an open part of its own, and the
parent still open, the skill SHALL check the criteria and hand the closing to the person. The skill SHALL NOT
close a parent by command. After opening the pull request of any part, the skill SHALL read the issues it closes and
correct the body when they are not the intended ones. An open pull request that closes the parent while another
part is open SHALL be reported.

When the analysis shows several independent results, or a surface of size L or XL that the item did not foresee,
the skill SHALL stop before the plan and ask whether to go ahead whole or to go back to the `backlog` skill to
split it. An existing issue that is split SHALL be the parent of its parts, whatever their number.

#### Scenario: Running on a parent proposes the next part

- **WHEN** the skill runs on an issue with one closed part, one free part and one part blocked by the free one
- **THEN** it lists the three with their state, proposes the free one and waits for the answer
- **AND** no plan is presented for the parent itself

#### Scenario: Several free parts

- **WHEN** two parts are free and the second in the list has the higher priority
- **THEN** the proposal is the second one, and the first is named as also free

#### Scenario: Every open part is blocked

- **WHEN** no open part is free
- **THEN** the run stops, names the blockers, and no card moves

#### Scenario: A part another session started is not proposed

- **WHEN** the first unblocked part has its card in the in-progress column or an open pull request
- **THEN** it is shown as under way, and the next free part is proposed

#### Scenario: The parent's card follows the first part

- **WHEN** the plan of the first part is approved
- **THEN** the parent's card reads in progress, after passing through ready
- **AND** when a later part starts, the parent's card is not asked to go back

#### Scenario: The last part closes the parent

- **WHEN** every other part is closed and every criterion of the parent was proven
- **THEN** the pull request of the last part carries a closing reference to the part and one to the parent

#### Scenario: An unproven criterion keeps the parent open

- **WHEN** the last part is ready and one criterion of the parent has no proof
- **THEN** the pull request closes only the part, and the report names the criterion
- **AND** the list of issues the pull request closes, read from GitHub, does not contain the parent

#### Scenario: A part the account cannot see

- **WHEN** GitHub counts more parts than it lists
- **THEN** the skill says that there are hidden parts, and no pull request closes the parent

#### Scenario: A part added while the last one is in review

- **WHEN** a pull request that closes the parent is open and the skill runs on a part created after it
- **THEN** the report names that pull request and asks for the parent's closing line to be removed before the merge

#### Scenario: An item that proved too large

- **WHEN** the analysis finds three independent results in one item
- **THEN** no plan is presented, and the skill asks whether to go ahead whole or to split it with the backlog skill

#### Scenario: An issue without parts

- **WHEN** the issue has no sub-issues and no parent
- **THEN** the run shows nothing about sets
