## Context

The README rules of `documentation` are all of the form "must carry": the lead sentence, the
`## Documentation` index, a quick start of 3 to 5 commands. None is of the form "must not carry",
and the page checker has no rule about a README's size. The document map and the ownership table
already give every other kind of fact an owner; what was missing is the instruction that sends a fact
there instead of letting it land in the README, and a check that notices when it did not.

## Goals / Non-Goals

**Goals:**

- One closed list of README contents, and an owner — or "no document" — for everything else.
- One budget, 200 lines, kept as one constant, with its measured source in one reference.
- A finding that says where each long section goes, so the fix is in the message.

**Non-Goals:**

- Cutting this repository's README (issue #398) or any other repository's.
- A size budget for any document other than the README and its mirror.
- Changing the document map or the ownership table.

## Decisions

### The closed list follows the ownership table, it does not edit it

The issue names five things a README carries: the what and why, install and quick start, the
shortest usage example, the `## Documentation` index, links to contributing and the license. The
ownership table already gives the README one more fact — the development-commands table
`Command · What it does` — and changing that table is out of scope. The list therefore carries that
table too, under the same budget, so the list and the table cannot contradict each other.

### 200 lines, between the two groups measured

The entry READMEs measured run 50 to 122 lines; the READMEs that are also usage guides run 248 to
1,157. 200 lines leaves room for the closed list with a full index table and a short usage example,
and sits below every README measured that carries a usage guide. A tool whose README is its usage
guide moves that guide to a declared page: the risk is recorded in the source, and the finding points
to the destination instead of only failing.

### Lines are counted the way R1 counts them

`len(lines)` after fences are blanked, which keeps the count of a file's lines. At 200 the README is
within the budget; at 201 it is over.

### The finding names the longest sections and their owner

The three longest top-level sections are named with their size. The owner is read from the
heading's words against a small table drawn from the map and the ownership table (setup, architecture,
API, operations, security, requirements, decisions, changelog, contributing). A heading the table
does not recognize is reported as "no slot in the map" — the writer then declares a page or cuts it.
The owner is written in the README's own language tree: `docs/en/` for `README.md`, `docs/pt-BR/` for
`README.pt-BR.md`.

### Which files are READMEs

`README.md` and `README.<language>.md`, wherever they sit. A nested README is its directory's entry
document (the same reasoning that stopped L2 reporting it), and it owes the same brevity.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| README contents and size | `documentation` | already canonical — this change adds the closed list and the budget to the README section |
| Where each fact lives | `documentation` (*One fact, one document*) | already canonical — the closed list links it, does not restate it |
| A budget number carries its measured source | `verify-before-claiming` | link — the source lives in `information-architecture.md`, R8 |
| A detector's self-test runs in CI | `skills-authoring` (spec) | already canonical — the new rule enters `SELFTEST_CASES`; the CI step already runs it |

## Risks / Trade-offs

- **A budget too tight for tools whose README is the usage guide.** The source records the measured
  range, and the finding names where each section goes.
- **The number becomes a goal.** The closed list says what must stay; cutting a quick start to pass is
  itself a defect, and the skill says so.
- **Heading words are a weak signal for the owner.** A heading the table does not know is reported as
  having no slot, never guessed into one.

## Open Questions

None.
