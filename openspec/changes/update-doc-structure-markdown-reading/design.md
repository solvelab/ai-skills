## Context

`check-doc-structure.py` at `69fa4f3`: `strip_fences` toggles on any line matching `FENCE`, and `HEADING`,
`TABLE_ROW`, `LINK_TARGET` and `ALERT` are matched against single lines with no notion of the block around them.
GitHub's answers below were read from `gh api markdown` with synthetic pages on 2026-12-22.

## Goals / Non-Goals

**Goals:** the 31 cases of #431 answer as GitHub renders them, or are a written known limit; no traceback.

**Non-Goals:** new rules or limits; a complete CommonMark parser; `check-doc-layout.py`; renderers other than GitHub.

## Decisions

- **One block reader instead of one more regular expression per case.** Of the 31 cases, those about blocks, tables,
  quotes and alerts depend on where the line sits (inside which quote, list item, paragraph or fence). Patching each
  expression leaves the combinations broken. The reader keeps a stack of quotes and list items and one open leaf
  (paragraph, fence, comment, table). Alternative rejected: a Markdown library, because the file is copied into
  projects that install nothing for it.
- **Line endings are LF, CR and CRLF only**; the byte order mark is dropped; bytes that are not UTF-8 are replaced, and
  a line on stderr says so.
- **A file or folder that cannot be read** is named on stderr and the exit code is 2; the other pages are still checked.
- **Fence:** closes on the same character, at least as long, indented by at most 3, with nothing after it. A backtick
  fence whose info string has a backtick is inline code. It also ends with its quote or list item.
- **Comment:** block comments only, from a line that starts one to the line holding `-->`; unclosed, to the end of
  the page, even when its list item or quote ended: GitHub hides that text too. An inline comment does not hide the next line: GitHub renders a heading there.
- **Front matter:** `---` on line 1, a `key:` line, a closing `---`. A page that opens with a thematic break is not
  front matter.
- **Table:** a header line followed by a delimiter row with the same number of columns, with or without outer pipes.
- **Alert:** the marker is read on the first text line of a quote. The type is whatever the brackets hold, a space
  or an accent included; a marker followed by `(`, `[` or `:` is a link.
- **Anchor:** from the rendered text (code kept literally, emphasis, tags, images and link addresses removed,
  entities and escapes decoded); keeps letters, marks, digits, connectors, joiners, hyphen and space; repeated
  anchors get `-1`, `-2`. Headings inside a quote or a list item take a number, as on GitHub, and are not sections.
- **Index:** the exempt heading is the one used as the index, not every heading with such a name. Among headings with
  an index name, the index is the one whose block links the most anchors, the first one in a tie.
- **R2** measures the same rendered text used for anchors.
- **R4, missing fields: known limit.** The rule's page states "A field that does not apply is omitted, never
  reordered", and its two correct examples omit the range. Requiring the four fields would be a new rule and would
  reject the skill's own examples; the checker cannot tell an omitted field from a forgotten one.
- **R6** is printed and left out of the exit code; the summary line keeps counting it.
- **Known limits kept or added in the docstring:** Setext headings and HTML tables (already there); HTML blocks other
  than comments; an alert nested in a list or another quote, which GitHub shows as a plain quote whatever its type; a
  pair of `_` inside a bare URL; a block comment opened in a list item and closed at column 0; footnotes; the
  number a Setext or HTML heading takes; an `<a name>` written by hand; a page whose opening rule looks like front matter.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| page rules R1 to R8 and what the checker cannot judge | documentation | already canonical |
| how much code the reader may cost | lean-code | already canonical, not restated |

## Risks / Trade-offs

- Rewriting the reading changes answers that are right today: every page tracked in this repository is run through
  the old and the new script, and each difference is explained in the pull request.
- A pathological page could make an expression slow: long lines and deep nesting enter the adversarial review with a
  time limit.
- R2 on rendered text can accept a cell whose source is long: that is the rule's own subject, prose a reader sees.
