## Why

The page checker of the `documentation` skill reads Markdown with one regular expression per construct, so it
rejects correct pages and accepts wrong ones (issue #431). The 31 cases found while measuring #418 were replayed on
`69fa4f3` and all 31 still give the wrong answer. Consumers copy the script into their pipelines, where a wrong
answer blocks a page with no defect or publishes one that has it.

## What Changes

- The checker reads a page once, block by block, following quotes and list items, and every rule judges what that
  reading returns. Fences, indented code, HTML comments and front matter are not judged as text.
- Headings, tables and alerts are recognized in the forms GitHub renders; anchors are computed from the rendered
  heading text and numbered when they repeat; index links count in every form that reaches the anchor.
- R2 measures the text a reader sees in the cell. R3 does not count the header row, and accepts an option section
  at any heading level. R6 stops at a level-1 heading.
- **Exit code:** a run whose only findings are R6 exits 0. The finding is still printed. Today it exits 1.
- No file or folder name, encoding or permission stops the checker with a traceback.
- The option entry with missing fields stays accepted and becomes a written known limit: the rule's own page says a
  field that does not apply is omitted.
- One self-test per fixed case.

## Capabilities

### New Capabilities

### Modified Capabilities
- `skills-catalog`: the documentation layout requirement gains how the page checker reads a page and what R6 does
  to the exit code

## Impact

Skill `documentation` (`references/check-doc-structure.py`,
`references/information-architecture.md`, `SKILL.md`, version 4.4.0) and its generated copies.
No catalog composition change. A consumer may see new findings on pages whose defect was hidden, and loses the ones that
were wrong; a pipeline that failed only on R6 starts passing.
