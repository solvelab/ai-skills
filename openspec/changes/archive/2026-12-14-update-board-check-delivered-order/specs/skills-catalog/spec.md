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
view, the column limit and the sum of Estimate among them. The order and the grouping of a view the API does show, so the
standard SHALL carry the order of Delivered (by closing date, newest first, not grouped) and the check SHALL compare it
like that of any other view: a different order, or any grouping, is a *different* deviation that says where to click, and
the order of Delivered SHALL NOT be on the "check by eye" list. The order of Delivered is marked in the standard as one the
script never applies, because GitHub refuses the closing date when a view is created.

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

#### Scenario: Delivered with another order

- **WHEN** the Delivered view is sorted by another field, or in ascending order
- **THEN** the report lists it as *different*, with the order found and where to click

#### Scenario: Delivered grouped

- **WHEN** the Delivered view is grouped by Status or by any field
- **THEN** the report lists it as *different*, with the grouping found and where to click
