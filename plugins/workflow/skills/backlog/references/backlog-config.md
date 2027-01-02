# Config schema

Two files, same schema. Field *names* only — IDs are resolved at runtime, never persisted.

| Mode | File | When |
|---|---|---|
| Repo | `.github/backlog.yml` (repo root) | cwd is inside a git repository |
| Workspace | `backlog.yml` (workspace root) | cwd is a directory whose visible subdirectories (name not starting with `.`) are git repos of one org |

**Precedence**: inside a repo, the repo's own `.github/backlog.yml` wins; if absent, inherit the
workspace `backlog.yml` from the parent directory (if any). That rule is file by file, and in repo
mode it covers `spec_rite` too: the file that wins answers for it, so a repo file without
`spec_rite` means `required` and the parent's file is not consulted for that key. Only in workspace
mode is `spec_rite` resolved key by key, for each affected repo, so the policy a child answers to
does not depend on the session running from the workspace root. A level that does not declare the
key — no file, or a file without `spec_rite` — passes to the next:

| Order | `spec_rite` of an affected repo, workspace mode only, comes from |
|---|---|
| 1 | the affected repo's own `.github/backlog.yml` |
| 2 | the workspace `backlog.yml` in the cwd |
| 3 | neither declares it and the repo runs the workflow ⇒ `policy: required` (*Spec rite* below) |

Commit the file — teammates inherit the setup on clone; it contains no secrets (auth is each user's
own `gh` login).

## Repo mode example

```yaml
version: 1
project:
  owner: my-org        # org or user that owns the Project v2
  number: 1            # gh project list --owner my-org
# repo: my-org/my-repo # optional override; default = origin remote
fields:                # Project field names as shown by gh project field-list
  status: Status
  priority: Priority
  size: Size
  estimate: Estimate
defaults:
  status: Backlog      # column for newly created items

# Optional — read by `execute-backlog` when it advances the card. Absent keys fall back to
# name heuristics; a name that is not among the board's Status options is warned about and
# skipped, never fatal. Canonical definition: skills/execute-backlog/references/board-sync.md
# (in the execute-backlog skill)
columns:
  ready: Ready
  in_progress: In progress
  review: In review
labels:                # optional: intent → existing repo label
  feature: enhancement
  bug: bug
assignees: []          # optional default assignees (GitHub logins)

# Optional — the repo's spec-driven policy. See "Spec rite" below.
spec_rite:
  tool: openspec
  policy: required

# Optional — maps difficulty tiers to models; its presence turns dispatched implementation on.
# See "Execution" below.
# execution: {ceiling: ..., tiers: {...}}

# Optional — the lowest quality score a change may be sent with; absent → 90. See "Quality" below.
# quality:
#   minimum_score: 90

# Optional — `off` turns the board standard check off. See "Board standard" below.
# board_standard: off
```

## Workspace mode example

```yaml
version: 1
project:
  owner: my-org
  number: 1
workspace:
  # repos: [api, worker, web]   # optional allowlist; default = every child dir with .git
  # issues_repo: my-org/planning # optional: force all issues into one repo;
                                 # default = primary affected repo per item
fields:
  status: Status
  priority: Priority
  size: Size
  estimate: Estimate
defaults:
  status: Backlog
```

## Spec rite (`spec_rite`)

The policy belongs to the repository, not to this skill: both backlog skills run against
repositories with different rites, so hardcoding one here would export a single project's process to
every project.

```yaml
spec_rite:
  tool: openspec        # which spec-driven workflow; read from openspec/config.yaml when present
  policy: required      # required | triage | none
```

| `policy` | Meaning |
|---|---|
| `required` | Every code-producing item declares a change; the only exit is a written waiver with a reason |
| `triage` | The workflow's own doctrine decides — `openspec`, *When a proposal is required* |
| `none` | The repository carries the workflow but does not gate on it |

**Key absent from the file that answers — at every level of the table above, in workspace mode —
while the workflow is present ⇒ `required`.** An unstated policy is the absence of a decision, not
permission to skip. No target repo runs the workflow ⇒ the whole gate is a no-op and the drafted
item carries no spec section; in workspace mode an affected repo without the workflow carries no
verdict.

The verdict this key produces is consumed by the `execute-backlog` skill (its protocol is the file
`skills/execute-backlog/references/spec-rite.md` in that skill), which re-checks it and may raise it.

## Execution (`execution`)

Maps each difficulty tier to the model and effort `execute-backlog` dispatches its slices with. The
tiers, and what puts a slice in each, are `agent-delegation`; only the names live here.

```yaml
execution:
  ceiling: strong       # strongest tier that may be dispatched; absent → strong
  tiers:
    light: {model: haiku, effort: low}
    standard: {model: sonnet, effort: medium}
    strong: {model: opus, effort: high}
```

- **Key absent** ⇒ no implementation is dispatched, unless the user's own rules bind the tiers.
- **`model`** is an alias the harness's agent call accepts. Claude Code's Agent tool takes `haiku`,
  `sonnet`, `opus` and `fable`, not a full model id.
- **A tier missing from the map, or a value the harness does not accept** ⇒ the plan says so and that
  tier is unbound. Never guess a replacement.
- **Which file answers** follows *Precedence* above, file by file. In workspace mode it is always the
  workspace `backlog.yml`, for every affected repo: one run has one calling loop and one binding.

## Quality (`quality`)

The lowest score, from the quality review of `execute-backlog`, that a change may be sent with.

```yaml
quality:
  minimum_score: 85     # whole number from 0 to 100; absent → 90
```

- **Key absent** ⇒ the minimum is 90.
- **Any other value** (above 100, negative, a fraction, a quoted number, a text) ⇒ it is reported and 90 is used.
- **Block form only**, as above: the config reader takes the inline `quality: {minimum_score: 85}` as a text, so it
  is reported and 90 is used.
- **Which file answers** follows *Precedence* above, file by file. In workspace mode each affected repo has its own
  answer: its `.github/backlog.yml` when it has one, even without `quality`, else the workspace `backlog.yml`.

It is consumed by the `execute-backlog` skill (its protocol is the file
`skills/execute-backlog/references/quality-gate.md` in that skill).

## Board standard (`board_standard`)

The skill compares the configured board with the standard in
[`board-standard.json`](board-standard.json), using [`check-board.py`](check-board.py).

- **Key absent** ⇒ the check runs and only warns: how the board differs from the standard, the open cards that have
  been in the in-progress or review column for more than 7 days (`stalled_after_days` in the standard file), and the
  closed issues outside Done.
- **`board_standard: off`** ⇒ none of these warnings, for a project that chose another board.
- `check-board.py --apply` corrects the board after an approval; the flow is in SKILL.md, *Bring the board to the
  standard*.
- Names changed in `columns`, `defaults.status` and `fields` are respected, in the reading of the cards too. Without the
  in-progress, review or Done column the cards are reported as not checked, never as zero.
- **Which file answers** follows *Precedence* above, file by file.
- Without the `execute-backlog` skill beside this one the check answers "not checked": it reuses that
  skill's config reader, `skills/execute-backlog/references/move-card.py` (in the `execute-backlog` skill).

## Mirroring an item onto a second board (`extra_projects`)

A repository can be relevant to more than one Project: a website repo whose game page is tracked on
that game's board, a shared library tracked by each consuming squad. An issue may belong to several
Projects at once, so the item is **added** to each — never moved.

```yaml
project:                 # the primary board — owns field values and the lifecycle
  owner: solvelab
  number: 2
extra_projects:          # optional mirrors, in addition to the primary
  - owner: DriveZoneFivem
    number: 1
    # status: Backlog    # optional; default = the primary's defaults.status
```

Rules:

- The primary Project stays the source of truth: `fields:`, `defaults:` and `columns:` describe it.
- On each mirror the skills set **Status only**, using the option whose *name* matches (option IDs
  are per-board and must be resolved fresh for each one — two boards cloned from the same template
  can even share option IDs, which makes copying them look like it works right up until it doesn't).
- Priority/Size/Estimate are left untouched on mirrors. An org **issue field** (Priority in a
  solvelab board, say) cannot be set from another org's Project anyway.
- A mirror that fails — board gone, no Status field, no matching option — produces a warning and is
  skipped. It never fails the run and never blocks the primary board.
- Cards on different boards drift: whoever moves one by hand should move the other. The skills only
  sync the transitions they perform themselves.

## Validation rules

- `project.owner` and `project.number` are required; anything else is optional.
- Each entry in `extra_projects` requires `owner` and `number`; `status` is optional.
- Unknown keys: warn and ignore (forward compatibility).
- A `fields:` entry naming a field that does not exist in the Project → warn + skip that field at
  creation time (do not fail the run).
- `defaults.status` must be one of the Status options returned by `gh project field-list`;
  otherwise warn and leave Status unset.
