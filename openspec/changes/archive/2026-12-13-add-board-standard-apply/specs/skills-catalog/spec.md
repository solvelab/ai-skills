## ADDED Requirements

### Requirement: A board can be brought to the standard

The script that checks a board SHALL also apply the board standard to one board, from the deviations the check found and
from no other description of the standard. Asked to apply, it SHALL first show the list of changes, the items left for
the screen and a code, and write nothing. It SHALL write only when called again with that code, and SHALL refuse the code
when the board or the list changed in between, showing the new list.

Before the first write it SHALL save a copy of the configuration of the board and of the values of its cards, outside the
repository, and report where. When the copy cannot be saved or the cards cannot be read, nothing SHALL be written.

The script SHALL NOT delete a view, a field, a column or a card, and SHALL NOT change the options of a field that exists.
A view that still has the original configuration of GitHub MAY be adjusted into a standard one; any other view SHALL be kept
as it is, and the standard one created beside it. A view outside the standard SHALL be reported as one that can be deleted
by hand. A view that shows the right cards and differs only in order, grouping or visible fields SHALL go to the list for
the screen. Running it again SHALL NOT add another copy of a view it already created. A missing field SHALL be
created, linking the issue field of the organization when it has one with that name; a field of another type SHALL be
reported and not replaced. A description or a README SHALL be written only where there is none, with the text shown before
the approval.

Each write SHALL be read back. A change the API refuses SHALL go to the list for the screen without stopping the others.
When GitHub stops answering, the run SHALL stop and say what was done, what is not known and what was not done. After the
writes the cards SHALL be read again, and a card or a value that is not as before SHALL be reported. The last line SHALL say
whether the board is in the standard or what still keeps it out.

The list for the screen SHALL say where to click for each item: the automations that are off, the Type field in the views,
the order of Delivered, the column limit and the sum of Estimate among them.

The skill SHALL offer the correction when the board is out of the standard and SHALL NOT approve it for the person.

#### Scenario: The list comes before any change

- **WHEN** the standard is applied with no approval code
- **THEN** the list of changes, the list for the screen and the code are shown, and the board is not changed

#### Scenario: The board changed after the list was shown

- **WHEN** the code was given for a list that no longer matches the board
- **THEN** nothing is written, and the new list is shown with a new code

#### Scenario: A board with the default views

- **WHEN** the approved list is applied to a board that still has the original views of GitHub
- **THEN** the check reports no deviation that the API can correct
- **AND** the default views with no place in the standard are kept and reported

#### Scenario: A view the person changed

- **WHEN** the board has a view named Backlog with a filter the person wrote
- **THEN** that view stays as it is, and a standard one is created beside it

#### Scenario: A second run

- **WHEN** the standard is applied again to a board that was just corrected
- **THEN** there is no change to approve, and nothing is written

#### Scenario: GitHub stops answering halfway

- **WHEN** a write gets no answer
- **THEN** the run stops and names the changes that were done, the one that is not known and the ones that were not done

#### Scenario: A field with the same name and another type

- **WHEN** the board has a field with the name of a standard one and another type
- **THEN** the field is not changed, and the report says what has to be decided by hand

## MODIFIED Requirements

### Requirement: The backlog board standard is data and can be checked

The `backlog` skill SHALL ship the board standard as a data file: the Status columns in order, the fields with type
and options, the views with layout, filter, order, grouping and visible fields, the automations that must be on, and
the presence of a description and a README. It SHALL be the only description of the standard.

The skill SHALL ship a script that compares the configured board, or a board given by owner and number, with
that file. For each deviation the report SHALL say what was expected, what was found and what it causes, in one of two
levels: *broken* when the skills or the automatic moves depend on it, such as a column, a field or an automation, and
*different* when it only affects reading. Broken deviations SHALL come first.

Column and field names changed in the configuration SHALL be respected, inside the filters of the views as well. An extra
view, field, automation or visible field SHALL NOT be a deviation. When several views have the name of a standard one,
the closest to the standard SHALL be the one compared.

What the API does not show SHALL be listed as "check by eye" in every report, never as approved: the Type field in a
view, the order by closing date, the column limit and the sum of Estimate among them.

The exit status SHALL separate in the standard, out of the standard and not checked. A missing configuration, a board
that cannot be read and an answer cut by pagination SHALL be reported as not checked, with the reason. The check SHALL
write nothing to GitHub, and the self-test of the script SHALL run in CI without network.

#### Scenario: The reference board passes

- **WHEN** the check runs on the board the standard was taken from
- **THEN** it reports no deviation and lists what has to be checked by eye

#### Scenario: A board with the default views

- **WHEN** the board still has the views GitHub creates
- **THEN** each missing or different view is listed as *different*

#### Scenario: A board without Priority and with automations off

- **WHEN** the board has no Priority field and has automations turned off
- **THEN** each one is listed as *broken*, before any view

#### Scenario: A board with more than the standard asks

- **WHEN** the board has every item of the standard plus other views and fields
- **THEN** it is in the standard

#### Scenario: A board that cannot be read

- **WHEN** there is no configuration, or GitHub does not return the board
- **THEN** the report says the board was not checked and why, with an exit status of its own

#### Scenario: Renamed columns

- **WHEN** the configuration renames a column and the board uses that name in the column and in the filters
- **THEN** neither is a deviation

#### Scenario: Two views with the same name

- **WHEN** the board has a view named as a standard one that the person changed, and another with that name in the standard
- **THEN** the view is not a deviation
