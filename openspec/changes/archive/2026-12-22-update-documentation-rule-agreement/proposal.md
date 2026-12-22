## Why

A page cannot meet every rule of the `documentation` skill at once, and five other skills carry a small wrong
statement (issue #417, audit #408). The maintainer decided on 2026-12-22: a README is exempt from the index rule,
and the rule that every document names an owner is removed.

## What Changes

- `documentation`: README and mirrors exempt from R1, in the text and in `check-doc-structure.py`; one-shot records
  named as the other exception; the "every document names an owner" bullet removed (the fact-ownership rule stays);
  R4 accepts English field names beside the Portuguese ones; owned tables identified in the templates; template
  mandatory parts aligned; example indexes mark the omitted sections.
- `sprite-animation`: the height check compares scale within one posture and fails a seated figure as tall as a standing one.
- `svg-animation`: drop the wrong count of `r3f-*` skills.
- `claude-statusline`: the empty case names what to remove from the input; the `$0.00` warning goes. Prices untouched.
- `bug-hunter`: drop the sentence that allows two requests.
- `api-resilience-testing`: the summary and terminology only when asked.

## Capabilities

### New Capabilities

### Modified Capabilities
- `skills-catalog`: documentation layout, sprite sheet animation and tooling-skill output requirements

## Impact

Skills `documentation`, `sprite-animation`, `svg-animation`, `claude-statusline`, `bug-hunter`,
`api-resilience-testing`, their generated copies, and their versions. No catalog composition change. A consumer
running the page checker stops getting R1 on a long README.
