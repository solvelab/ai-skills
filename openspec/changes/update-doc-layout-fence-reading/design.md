## Context

At `1ca8bab`, `strip_fences` and `code_blocks` of `check-doc-layout.py` toggle at each line matching `FENCE`, which
carries neither kind nor length. `check-doc-structure.py` walks the page with a stack of quotes and list items
(`read_blocks`) and was compared with GitHub's own renderer in #431.

Two versions were written in a temporary folder and measured on 13 pairs of pages, all of them wrong today:

| | Small fix here (kind and length in `FENCE`) | Reuse of `read_blocks` |
|---|---|---|
| cases right, of 13 | 8 | 13 |
| lines in `check-doc-layout.py` | +20 / -22 | +22 / -21 |
| lines in `check-doc-structure.py` | none | +7 / -1 |
| places that decide where a fence ends | 2 | 1 |
| this repository's result | the same 7 findings | the same 7 findings |
| layout file copied alone | works | needs a guard, not in the count above: about 6 lines |

The five cases the small fix misses: a fence opened on a list item's line, a fence mark in indented code, a mark
indented by four inside a fence, a fence that ends with its list item, and a fence mark in an HTML comment. Each needs to know
what holds the line, which is what `read_blocks` already does.

## Goals / Non-Goals

**Goals:** one answer per page in both checkers; the example of #441 and a different nested block reported as they are.

**Non-Goals:** new rules, or a change in what L1 to L7 ask; tables without outer pipes; headings in comments, which the
layout checker keeps counting as today.

## Decisions

- **Reuse the page checker's reading.** It costs about the same number of lines and leaves one place that decides. The
  alternative above was rejected: it fixes the issue's example and leaves the same defect in five other forms.
- **`Page` gains `fences`:** the opening line number and the lines of each fenced block, collected where `read_blocks`
  already recognizes them. Only this field is used, so what the layout rules read outside a fence stays as it is.
- **Loaded by path**, as `check-prose-locale.py` loads its sibling: the file name has hyphens, and
  `sys.dont_write_bytecode` keeps `__pycache__` away from the shipped files.
- **No sibling, no verdict:** missing file, or one without `fences` → one line on stderr and exit code 2. Exit code 1
  means findings. A fallback reading would be the second truth this change removes; treating it as L5 treats its missing
  engine would skip L1, L6 and L7 and still exit 0. L5 differs because its engine ships in another plugin; these two files share one folder.
- **A block that GitHub does not render as a fence is not compared by L6.** In a `- ` item, a fence indented by six
  spaces is indented code or plain text on GitHub. Today L6 compares it by accident. It becomes a written
  known limit, and so does an owned table written inside such a block, which L7 would then read.
- **CI:** the layout self-test gets its own step. A change in the page checker can now break the layout checker, and
  nothing in the pipeline runs that self-test today.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| where a fenced block ends | documentation (`check-doc-structure.py`) | move from `check-doc-layout.py` |
| how much code the change may leave | lean-code | already canonical, not restated |

## Risks / Trade-offs

- A consumer that updates one file only gets exit code 2 → the message names the file and the version to copy. A code search
  in `solvelab` and `didevlab` found no copy outside this repository; other owners were not searched.
- L6 stops comparing a fence indented too far (above) → known limit in the docstring. In this repository 72 pages have
  such a block, all under `openspec/`, which the checker skips; no section or table of any of the 1133 tracked pages is read differently.
- A page is parsed in full to find its fences → the run on this repository went from 0.65 s to 0.80 s.
