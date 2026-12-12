---
name: openspec
description: >-
  Vanilla OpenSpec spec-driven workflow: explore → propose → validate --strict → apply → archive. Use
  when a project has an openspec/ directory and the task involves planning or proposing a change,
  creating a proposal/spec, implementing tasks from a change, or archiving a completed change — or when
  the user mentions OpenSpec, /opsx, proposal, spec delta, or change-id. Covers proposal.md / design.md
  / tasks.md / spec delta formats and when a proposal is (not) required. For the DriveZone forked-schema
  variant use openspec-drivezone.
metadata:
  author: solvelab
  version: 1.1.3
  category: process
license: MIT
compatibility: Works in Claude Code, Claude.ai, and any environment with filesystem access.
---

# OpenSpec — vanilla spec-driven workflow

> **Verified against**: `openspec 1.6.0` (`@fission-ai/openspec`). Probed on 2026-09-05: every
> subcommand this skill prescribes exists (`validate`, `list`, `spec list --long`, `update`,
> `archive`, `instructions`, `new change`, `init`, `status`, `templates`) and `--strict`,
> `--all`, `--type`, `--no-interactive`, `--long` are in `--help`; `openspec validate <id>
> --strict` reported a change whose `tasks.md` carries no mandatory group as valid, so the CLI
> checks delta format only. **Disclosed**: `openspec spec list` prints a deprecation warning on
> 1.6.0 — "Prefer verb-first commands (e.g., `openspec show`, `openspec validate --specs`)"; the
> noun-first form still works and stays here until this pin moves. Probed on 2026-12-12 against
> `openspec 2.4.0` only for the section *On OpenSpec 2.x*; everything else keeps the 1.6.0 pin.

[OpenSpec](https://github.com/Fission-AI/OpenSpec) structures a change as a validated proposal before
any code: **explore → propose → validate → apply → archive**. Specs are the source of truth; changes
are deltas against them.

## Quick checklist

- Search existing work first: `openspec spec list --long`, `openspec list`.
- Decide scope: new capability vs modify existing capability.
- Pick a unique change-id: kebab-case, **verb-led** (`add-`, `update-`, `remove-`, `refactor-`).
- Scaffold `proposal.md`, `tasks.md`, `design.md` (only if needed), and one delta spec per affected
  capability.
- **Every change needs at least one delta.** A change with no `specs/<capability>/spec.md` fails
  validation, strict or not. When the work genuinely changes no requirement (a correction, a tooling
  change), do not invent a new requirement to satisfy the tool — express the change as
  `## MODIFIED Requirements` on the requirement it refines, restating it in full with its scenarios.
  A near-duplicate `## ADDED` requirement is the wrong answer: it splits the doctrine.
  - From CLI **1.7.0** on, `skip_specs: true` in the change's `.openspec.yaml` lets a change that
    touches no specs validate with zero deltas. On **1.6.0** the key has no effect: treat the delta
    as mandatory there.
- Validate: `openspec validate <change-id> --strict` — fix until it passes.
- **Do not start implementation until the proposal is approved.**

## When a proposal is required

Create one for: new features/capabilities, breaking changes (API/schema), architecture or pattern
changes, behavior-changing optimizations, security-pattern updates. Skip it for: bug fixes restoring
intended behavior, typos/formatting/comments, non-breaking dependency bumps, config tweaks. Unclear →
propose (safer).

## Lifecycle

| Stage | Command / skill | What it does |
|---|---|---|
| Explore | `/opsx:explore` | Thinking-partner mode: read the codebase, align the requirement — no implementation. |
| Propose | `/opsx:propose <name>` | Creates the change and generates proposal → spec deltas → design → tasks. |
| Validate | `openspec validate <id> --strict` | **Gate before coding.** Checks the delta specs only: the change needs at least one delta, and every requirement in a delta needs at least one `#### Scenario:` — both rejected with or without `--strict`; the flag promotes WARNING-class findings to failures. Headings in `proposal.md`/`design.md`/`tasks.md` are NOT checked in either mode (see *What `--strict` measures*). |
| Apply | `/opsx:apply [<id>]` | Reads proposal/specs/design/tasks, implements each task, marks `[x]`. |
| Archive | `/opsx:archive [<id>]` | Verifies completeness, syncs delta specs into `specs/`, moves the change to `archive/`. |

## Artifact formats

**`proposal.md`** — `# Change: <title>`, `## Why` (1–2 sentences), `## What Changes` (bullets; mark
**BREAKING**), `## Impact` (affected specs + code).

**Spec deltas** — `changes/<id>/specs/<capability>/spec.md`, one file per affected capability:

```markdown
## ADDED Requirements
### Requirement: <name>
The system SHALL ...

#### Scenario: <case>
- **WHEN** ...
- **THEN** ...

## MODIFIED Requirements   (repeat the complete modified requirement)
## REMOVED Requirements    (add **Reason** and **Migration**)
```

Every requirement needs at least one `#### Scenario:` — the CLI rejects a delta without one as an
ERROR in both modes, with or without `--strict` (see *What `--strict` measures*).

**`tasks.md`** — numbered groups of checkboxes (`- [ ] 1.1 ...`). Mark `[x]` immediately after each
task is done and validated, not in a batch at the end.

**`design.md`** — only when the change is cross-cutting, adds a dependency, touches data models,
has security/performance/migration complexity, or has open technical decisions. Skeleton:
`## Context`, `## Goals / Non-Goals`, `## Decisions` (with alternatives considered), `## Risks /
Trade-offs`, `## Migration`.

### What `--strict` measures

The proposal/design skeletons above are conventions the CLI does not read. Probed on OpenSpec CLI
1.6.0 (2026-09-04), each case run twice — `openspec validate probe` and `openspec validate probe
--strict` — on a change whose `proposal.md` was one line of plain text (no `## Why`, no `## What
Changes`, no `## Impact`):

| Delta under `specs/` | Without `--strict` | With `--strict` |
|---|---|---|
| One requirement with a Scenario | `Change 'probe' is valid`, exit 0 | same |
| The Scenario removed | `✗ [ERROR] … ADDED "Probe requirement" must include at least one scenario`, exit 1 | same |
| No `specs/` at all | `✗ [ERROR] file: Change must have at least one delta`, exit 1 | same |

So the delta-format checks — at least one delta, every requirement with at least one
`#### Scenario:` — are ERRORs that fail with or without the flag, and no mode reads the sections of
`proposal.md`, `design.md` or `tasks.md`. What `--strict` adds is the treatment of WARNING-class
findings: in the CLI source (`core/validation/validator.js`, `createReport`) a report is valid when
`errors === 0` and, under `--strict`, also when `warnings === 0`. No probe separated the two modes
on a change: the change path's two WARNING sites did not fire — a `## ADDED Requirements` header
with no requirement under it is rejected as an ERROR before it counts as a delta (`Delta sections
## ADDED Requirements were found, but no requirement entries parsed`, same output in both modes),
and the delta description the other site measures is generated by the parser, not read from the
file. The difference was observed on a main spec: `openspec validate probe-spec --type spec`
with a `## Purpose` of one word → `Specification 'probe-spec' is valid`, exit 0; the same with
`--strict` → `⚠ [WARNING] overview: Purpose section is too brief (less than 50 characters)`, exit 1.
A project that needs the proposal/design/tasks sections enforced adds its own gate (the DriveZone
fork does: `openspec-drivezone`, *The hard gate*).

## Directory layout

```
openspec/
  config.yaml               # schema + project context and rules (project.md is the pre-1.0 form)
  specs/<capability>/spec.md      # current truth (updated only at archive)
  changes/<change-id>/            # active proposal
    proposal.md  design.md  tasks.md  specs/<capability>/spec.md
  changes/archive/<date>-<id>/    # completed changes = history + delta base
```

## Execution rules

- Always run `openspec validate <id> --strict` **before** implementing — it is the gate, not a
  formality.
- Never edit generated `/opsx` skills or `schema.yaml` by hand; they change via the CLI
  (`openspec update`) or a deliberate fork.
- Current specs live in `openspec/specs/`; `archive/` is history and the base for future deltas.

## On OpenSpec 2.x

Probed with 2.4.0 on 2026-12-12; the lifecycle, the file formats and the forked-schema commands are
the same. What changes:

- **No `/opsx:*` commands.** Each is a skill: `/openspec-explore`, `/openspec-propose`,
  `/openspec-apply-change`, `/openspec-archive-change`. `openspec update` deletes the old command
  files it generated.
- **`--strict` fails on more** — a requirement text over 500 characters (since 1.14.1), a Purpose
  still holding the text `archive` writes for a new capability, a Scenario with no WHEN/GIVEN or no
  THEN, a `tasks.md` with list items and no checkbox. All are warnings without `--strict`.
- **`init` installs skills globally** in a new project; `--scope project` keeps them in the repo.
- **It ships its own skill named `openspec`** (since 2.2.0). `init` and `update` replace a directory
  of that name in `.claude/skills/` or in a top-level `skills/` without asking. **Never run either
  one with 2.x in a repository that keeps its own `openspec` skill** — the `solvelab/ai-skills`
  catalog is one, and its rite gate refuses 2.x. Anywhere else, run `openspec update --dry-run`
  first and look for a `delete` on a skill you own.

## See also

- `openspec-drivezone` — a forked-schema variant that turns fallback/adversarial-testing/closure
  disciplines into mandatory validation gates; example of adapting this workflow per project.
