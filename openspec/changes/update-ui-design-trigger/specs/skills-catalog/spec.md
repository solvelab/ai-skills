## MODIFIED Requirements

### Requirement: UI design has a canonical home

The catalog SHALL contain one skill, `ui-design`, that governs the visual and textual quality of screens people
work in. It SHALL start from who uses the screen and what they know, SHALL require that each screen says what it
is for and what to do next, and SHALL keep names taken from code or a contract out of the main labels.

The skill SHALL state a floor that style never overrides — contrast, keyboard reach with visible focus, loading,
empty and error states, a 390 px width, reduced motion, and meaning never carried by colour alone — and each
floor row SHALL state the value or the observation that passes. A value that has neither a measurement nor a
published standard behind it SHALL be marked as judgement.

The skill SHALL end in proof: every screen captured from the running application at desktop width and at 390 px,
each capture looked at, before the interface is called done. The measured pass criterion SHALL fail on a blank page and on a viewport that was not
applied. Where the interface cannot be run, the skill SHALL
require the visual result to be reported as unverified.

The description SHALL open with when to load the skill, before the first write, and SHALL cover a request that
only names the feature to build. Its boundary SHALL be stated in the description: pages meant to persuade, animation, the API client and FiveM
interface constraints belong elsewhere. External sources SHALL be credited with repository, commit and licence,
and no sentence SHALL be copied from a source whose licence the skill's own does not satisfy. The skill SHALL
fetch nothing at run time.

#### Scenario: A panel that works and cannot be understood

- **WHEN** a screen passes its tests and its main labels are contract names with no explanation of the screen
- **THEN** a review that follows the skill reports both as defects, naming the element and the replacement text

#### Scenario: Measurements of a page that did not load

- **WHEN** the measuring snippet runs on a blank page
- **THEN** its output shows that no text was measured, and the skill says that this is not a pass

#### Scenario: The interface cannot be captured

- **WHEN** the application cannot be run where the work is done
- **THEN** the delivery says that the visual result is unverified, instead of claiming it from the code

#### Scenario: A landing page is asked for

- **WHEN** the request is a page whose job is to convince a visitor
- **THEN** the description routes it away from this skill

#### Scenario: A request to build a screen names only the feature

- **WHEN** a session is asked to build a settings page and the request says nothing about how it should look
- **THEN** the description matches the request, so the skill can load before the screen is written
