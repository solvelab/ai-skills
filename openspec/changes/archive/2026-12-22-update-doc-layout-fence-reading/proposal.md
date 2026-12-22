## Why

The layout checker of the `documentation` skill takes every fence marker for an opening or a closing, so a page that
shows a code block inside another one makes it lose count (issue #441). A mirror that misses a section is then
reported as a code block that differs, and a nested block that really differs is not reported at all. The page checker
beside it had the same defect until #431.

## What Changes

- The layout checker takes where a fenced block starts and ends from the reading of the page checker
  (`read_blocks`), for the rules that depend on it: L1 (README index), L6 (sections and code blocks) and L7 (owned
  tables). Its own `FENCE` expression is removed.
- The page checker's reading also returns each fenced block it found. What it reports does not change.
- **Both files are needed together.** The layout checker alone, or beside an older page checker, says which file it
  needs and exits 2.
- One self-test per case, each failing on the current version; the layout self-test enters the CI, where only the one of
  the page checker runs today.

## Capabilities

### New Capabilities

### Modified Capabilities
- `skills-catalog`: the documentation layout requirement gains one reading of fenced blocks for both checkers, and what
  the layout checker does without its sibling

## Impact

Skill `documentation` (`references/check-doc-layout.py`, `references/check-doc-structure.py`,
`references/information-architecture.md`, `SKILL.md`, version 4.4.1), its generated copies, and one step in `.github/workflows/ci.yml`. No catalog composition change. A project that
copied only `check-doc-layout.py` has to copy the other file when it updates.
