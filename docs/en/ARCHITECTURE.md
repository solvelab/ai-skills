# Architecture

How the catalog is built: the canonical skills tree, the generated wrappers for each tool, the spec-driven rite that governs every change, and the gates that enforce it.

## Contents

- [Repository Structure](#repository-structure)
- [Multi-Tool Architecture](#multi-tool-architecture)
- [What is a skill?](#what-is-a-skill)
- [What is an agent?](#what-is-an-agent)
- [How each tool discovers skills](#how-each-tool-discovers-skills)
- [Spec-Driven Rite (OpenSpec)](#spec-driven-rite-openspec)
- [Lifecycle (/opsx commands)](#lifecycle-opsx-commands)
- [The four mandatory gates](#the-four-mandatory-gates)
- [Where enforcement actually happens](#where-enforcement-actually-happens)
- [Board integration](#board-integration)
- [Shared Conventions](#shared-conventions)
- [Built with](#built-with)

## Repository Structure

```
ai-skills/
├── skills/                                   # ★ Canonical skills (single source of truth)
│   ├── api-resilience-testing/
│   │   ├── SKILL.md                          # Frontmatter + full instructions (self-contained)
│   │   └── references/
│   │       └── negative-test-catalog.md      # Concrete negative-test examples
│   ├── documentation/
│   │   ├── SKILL.md
│   │   └── references/examples.md
│   ├── helm-migration/
│   │   ├── SKILL.md
│   │   └── references/examples.md
│   ├── bug-hunter/SKILL.md
│   ├── fivem-lua/SKILL.md
│   ├── fivem-fallback/SKILL.md
│   └── r3f-*/SKILL.md                        # React Three Fiber skills, one per topic
├── agents/                                   # ★ Canonical agents (Claude Code only, flat)
│   ├── grounding-researcher.md               # frontmatter + system prompt + output contract
│   ├── bug-hunter-analyst.md
│   ├── code-quality-reviewer.md
│   ├── code-readability-reviewer.md
│   ├── devils-advocate.md
│   └── skill-auditor.md
├── .claude-plugin/
│   ├── plugin.json                           # Claude Code plugin manifest (version-pinned)
│   └── marketplace.json                      # Claude Code marketplace catalog
├── plugins/                                  # Per-domain plugins (10 of the 11 marketplace entries)
│   └── <group>/                              # backend, devops, docs, fivem, frontend, game, nui, testing, tooling, workflow
│       ├── .claude-plugin/plugin.json        # ai-skills-<group> manifest
│       ├── skills/                           # Generated: copies of the group's skills
│       └── agents/                           # Generated: copies of the group's agents (3 of 10 groups)
├── openspec/                                 # Spec-driven rite: specs/, changes/, schemas/skills-rite/
├── research/                                 # Measurements behind a skill (e.g. svg-animation)
├── docs/en/                                  # Documentation: setup, architecture, operations, skills catalog, requirements
├── claude/
│   ├── global/personal-rules.md              # Maintainer's portable Claude Code rules (example)
│   └── skills/                               # Generated: thin wrappers for legacy CLAUDE.md installs
├── codex/
│   ├── AGENTS.md                             # Codex global index
│   └── skills/                               # Generated: @-include wrappers
├── cursor/rules/                             # Generated: .mdc rules with content inlined
├── copilot/instructions/                     # Generated: .instructions.md link wrappers
├── VERSION                                   # Single source of truth for the collection version
├── CHANGELOG.md                              # Keep a Changelog format
├── generate.sh                               # Regenerates all tool wrappers from skills/
├── install.sh                                # One-line installer with --tool flag
├── update.sh                                 # Sync + regenerate
├── scripts/
│   ├── set-version.sh                        # Version propagation (called by semantic-release)
│   ├── validate-skills.py                    # Skill content checks (C1–C13, list in its docstring) + selftest-validate-skills.py
│   ├── check-tsx-blocks.py                   # Type-checks the skills' tsx blocks; pinned packages and completions in tsx-check/
│   ├── validate-repo-hygiene.py              # Compiled artifacts, published counts
│   ├── validate-rite.sh                      # OpenSpec rite gate (+ validate-rite-evidence.py, validate-spec-rite.py)
│   ├── validate-skill-version.py             # Skill version gate (an edited skill moves its metadata.version, or the PR body waives it)
│   ├── smoke-install-scripts.sh              # install.sh + update.sh under a temporary HOME, against a local bare clone
│   └── scan-secrets.py                       # Credential scan (working tree gates, history reports)
├── .releaserc.json                           # semantic-release config (auto-versioning from commits)
└── README.md
```

- `skills/` — **Canonical skills** — self-contained `SKILL.md` per skill, open Agent Skills standard. Edit here.
- `agents/` — **Canonical agents** — one `<name>.md` per agent, flat (a subdirectory would change the name the agent is invoked under). Claude Code only; no wrapper tree. Edit here.
- `.claude-plugin/` — Claude Code plugin + marketplace manifests
- `plugins/` — Per-domain plugins (`ai-skills-<group>`), 10 of the 11 marketplace entries — each carries its own `.claude-plugin/plugin.json` and a generated `skills/` copy of the group
- `openspec/` — Spec-driven rite: `specs/` (current truth), `changes/` (active + `archive/`), `schemas/skills-rite/` (the forked schema)
- `research/` — Measurements behind a skill (e.g. `svg-animation`) — the numbers a skill's rule was derived from
- `claude/global/` — Portable global rules for Claude Code, `@`-included from `~/.claude/CLAUDE.md`
- `claude/skills/` — Generated wrappers for legacy `~/.claude/CLAUDE.md` installs
- `codex/skills/` — Generated OpenAI Codex wrappers using `@./path` file includes
- `cursor/rules/` — Generated Cursor .mdc rules with content inlined
- `copilot/instructions/` — Generated GitHub Copilot wrappers with markdown link references
- `scripts/` — CI gates and release plumbing: `validate-skills.py` (+ selftest), `check-tsx-blocks.py` (+ `tsx-check/`), `validate-repo-hygiene.py`, `validate-rite.sh` (+ `validate-rite-evidence.py`, `validate-spec-rite.py`), `scan-secrets.py`, `set-version.sh`

## Multi-Tool Architecture

The canonical skill lives in `skills/<name>/SKILL.md` — a **self-contained** file following the open [Agent Skills](https://agentskills.io/specification) standard (YAML frontmatter + full instructions + optional `references/`). Because it's self-contained, `npx skills`, the Claude Code plugin, and plain directory copies all work without this repo being present at a fixed path.

`generate.sh` derives all tool-specific wrappers from it:

```
skills/documentation/SKILL.md    ← ★ Single source of truth (self-contained)
        │
        ├── (used directly)  npx skills add · Claude Code plugin · ~/.claude/skills/ symlinks
        ├── claude/skills/documentation/SKILL.md        ← generated: frontmatter + "Read skills/…"
        ├── codex/skills/documentation/AGENTS.md         ← generated: @../../skills/…/SKILL.md
        ├── cursor/rules/documentation.mdc               ← generated: content inlined
        └── copilot/instructions/documentation.instructions.md  ← generated: markdown link
```

| Tool | Consumes | Mechanism |
|------|----------|-----------|
| **Any of 70+ agents** | `skills/<name>/` | `npx skills add solvelab/ai-skills` |
| **Claude Code** | `skills/<name>/` | Plugin marketplace, or symlinks in `~/.claude/skills/` |
| **OpenAI Codex** | `codex/skills/<name>/AGENTS.md` | `@./path` native include |
| **Cursor** | `cursor/rules/<name>.mdc` | Content inlined (no include support) |
| **GitHub Copilot** | `copilot/instructions/<name>.instructions.md` | Markdown link reference |

**Agents are the exception to that table.** A subagent dispatched into its own context is a Claude Code concept: Codex, Cursor and Copilot have no equivalent, so `agents/<name>.md` is copied into the plugin trees and into **no** wrapper tree. Inventing a stand-in for a tool that cannot dispatch would publish behaviour that does not exist. Everything under `skills/` stays portable.

## What is a skill?

A skill is a markdown instruction file that an AI reads before performing a task. It contains patterns, rules, and examples that guide the AI to produce consistent, high-quality output.

Think of skills as reusable expertise — instead of explaining your documentation style every time, you write it once and every AI tool follows it automatically.

## What is an agent?

An agent is a **separate worker**, not a document the assistant reads. A skill is knowledge injected
into the context that needs it; an agent runs a task in a context of its own, with its own tool
permissions, and hands back one narrow answer. The distinction is the whole point: an agent holds no
doctrine — it executes work under doctrine that lives in a skill, a hook or a script.

The catalog admits an agent only when the work passes three tests, **all three**:

1. **Reading weight** — it reads far more than it reports, so isolating it buys context back.
2. **Separable context** — it needs the task and the tree, not the conversation that led here.
3. **Checkable output contract** — the answer can be trusted without redoing the work.

Two out of three means the calling loop does the work itself. The full doctrine — those tests, the
three refused anti-patterns, model and effort tiering, and least-privilege `tools` — is the
[`agent-delegation`](../../skills/agent-delegation/SKILL.md) skill, and every agent below carries the
written reason it was admitted.

- **grounding-researcher**
  - What it does: Establishes ONE fact and reports the rung that answered, the evidence line, and the rungs it could not reach. Read-only; returns `not found` rather than a plausible substitute.
  - Why it is an agent, not a skill or a script: Climbing the research ladder can mean twenty reads — a lockfile, a vendored source, a `--help` — for one line of answer (weight). It needs the question and the tree, not the conversation (separable). Its output is a fixed five-field block (contract).
- **bug-hunter-analyst**
  - What it does: Attacks an implemented change on paper and returns the ranked attacks, the exact tests to write, the invariants worth generalizing, and the lines of attack that found nothing.
  - Why it is an agent, not a skill or a script: Reading a diff, its callers and its siblings is heavy; the report is short (weight). The change is the input (separable). Attacks and test cases are a checkable list (contract). It has **no write tools**: it returns what to write, and the calling loop writes it.
- **skill-auditor**
  - What it does: Audits one skill against `openspec/specs/skills-authoring` on the judgements `scripts/validate-skills.py` cannot make — restated doctrine, misleading cross-references, unbacked claims, drifted version pins. Advisory, never a gate.
  - Why it is an agent, not a skill or a script: A skill plus its references plus the spec is a large read for a short defect table (weight, contract). It is advisory by construction: the thirteen mechanical checks remain the authority, and this agent covers only what they explicitly do not.
- **devils-advocate**
  - What it does: Compares any delivery, under way or done, with the request it answers, and returns a verdict (`holds`, `holds-with-gaps`, `does-not-hold`), at most seven questions with evidence, the gaps, the improvements, what holds and what was not examined. A second round settles the questions. Advisory, never a gate.
  - Why it is an agent, not a skill or a script: It reads a whole delivery and the sources it cites to return one page (weight). It needs the request and the delivery, and the conversation that produced them would bias it (separable). Its answer has a fixed shape, and each question carries evidence the caller can open or is marked as a doubt (contract). Its trial on real deliveries is in [`research/devils-advocate/`](../../research/devils-advocate/README.md).
- **code-quality-reviewer**
  - What it does: Reads a code change as a senior developer of its stack, and returns a score from 0 to 100, the serious problems, the other problems, the doubts, what was there before, what is good and what was not examined. A script calculates the score from the answers to the checks of [`code-quality`](../../skills/code-quality/SKILL.md). A second review judges only what was disputed or corrected. Read-only.
  - Why it is an agent, not a skill or a script: It reads the change, everyone who uses what changed and the project in search of repetition, to return one page (weight). It needs the change and the request, and the conversation that wrote the code would bias it (separable). Every lost point has a file and a line, and the script checks that they exist (contract). The arithmetic is a script, because it needs no judgement. Its trial on real changes is in [`research/code-quality/`](../../research/code-quality/README.md).
- **code-readability-reviewer**
  - What it does: Says whether a person who knows the language, and not the project, could find the right place in the code a change leaves behind and change it. It takes two messages: after the first it predicts from names and folders, and after the second, which releases the code, it returns `READABLE: yes`, `no` or `none`, an explanation of the code in plain words, the simple changes it tried, and the obstacles of [`code-quality`](../../skills/code-quality/references/readability.md) with what would go wrong in each. A second reading judges only what was disputed or corrected. Read-only.
  - Why it is an agent, not a skill or a script: It reads the change, what it calls and the folders around it, to return one page (weight). It needs only the code, and the conversation that wrote it, or the request, would tell it what a name should have said (separable). Every obstacle has a file, a line and the simple change that would go wrong (contract). It is apart from `code-quality-reviewer` because that one receives the request. Its trials, with invented changes and against the answers of three models, are in [`research/code-readability/`](../../research/code-readability/README.md).

Agents are gated the way skills are: `scripts/validate-agents.py` checks frontmatter, limits, the
`When to invoke` section, an explicit `tools` declaration and the no-orphan law, and
`scripts/selftest-validate-agents.py` gates that validator in turn — a defect caught by the *wrong*
check fails the self-test too.

## How each tool discovers skills

- **Claude Code** — Natively discovers `SKILL.md` folders in `~/.claude/skills/`, `.claude/skills/`, and installed plugins. Matches skills to tasks using the YAML `description` field.
- **OpenAI Codex** — Reads `AGENTS.md` files from configured paths and walks the directory tree. Follows `@./path` includes automatically.
- **Cursor** — Reads `.mdc` files from `.cursor/rules/` in the project directory. Applies rules based on YAML `globs` or `alwaysApply` settings.
- **GitHub Copilot** — Reads `.instructions.md` files from `.github/instructions/`. Follows markdown link references to external files.

## Spec-Driven Rite (OpenSpec)

Every change to this repository runs through [OpenSpec](https://github.com/Fission-AI/OpenSpec) with a
project-local forked schema, **`skills-rite`** (`openspec/schemas/skills-rite/`, selected by
`openspec/config.yaml`). Specs are the source of truth; changes are validated deltas against them:

```
openspec/
  specs/<capability>/spec.md      # current truth (updated only at archive)
  changes/<change-id>/            # active change: proposal.md, design.md, tasks.md, specs/ deltas
  changes/archive/<date>-<id>/    # history + base for future deltas
  schemas/skills-rite/            # the fork: schema.yaml + artifact templates
```

## Lifecycle (`/opsx` commands)

| Stage | Command | What happens |
|---|---|---|
| Explore | `/opsx:explore` | Thinking-partner mode — align the requirement, no implementation |
| Propose | `/opsx:propose <idea>` | Scaffolds proposal → spec deltas → design → tasks with the gates below |
| Validate | `openspec validate <id> --strict` + `./scripts/validate-rite.sh` | Gate before any code |
| Apply | `/opsx:apply <id>` | Implements each task, ticks `[x]` with evidence |
| Archive | `/opsx:archive <id>` | After the pull request is merged, on its own branch: merges deltas into `specs/`, moves the change to `archive/` |

## The four mandatory gates

- `design.md` → `## Canonical Home & Cross-Links (MANDATORY)` — every cross-cutting rule names its
  single canonical skill; siblings link instead of restating.
- `tasks.md` → `## Simulation & Field Proof (MANDATORY)` (third-to-last group) — proof the artifact
  was **run**, not only read: the entry point exercised, a fragment of the output observed, and the
  case matrix as counts. A change touching no runtime artifact says so explicitly. It exists because
  a green selftest and a green pipeline still shipped two defects that only an end-to-end run
  surfaced (2026-08-26, issue #95).
- `tasks.md` → `## Quality Gates (MANDATORY)` (second-to-last group) — adversarial review of every
  touched skill: uniform frontmatter, English-only content, testable non-colliding triggers.
- `tasks.md` → `## Validation & Closure (MANDATORY)` (last group) — strict validation green, catalog
  discovery intact, docs updated, and the archive after the merge.

`tasks.md` also opens with `## Evidence & Sources (MANDATORY)` (first group) — what was read and
probed before anything was written. Evidence is what you *read*; simulation is what you *ran*.

## Where enforcement actually happens

The CLI's `openspec validate --strict` checks **delta-spec format only** — probe-verified on CLI
1.6.0, it does **not** check custom template sections, so the forked schema alone is advisory (it
feeds `/opsx` artifact generation). The **hard gate** is [`scripts/validate-rite.sh`](../../scripts/validate-rite.sh):
it requires the five gate headings in every active change (evidence group first, closure group
last) and runs
`openspec validate --all --strict`, wired as the **"OpenSpec rite gate"** step in
[`.github/workflows/ci.yml`](../../.github/workflows/ci.yml). Run it locally before pushing — CI is the
backstop, not the first line.

Every check above iterates over *active changes*, which means a pull request that opened none used to
pass them all vacuously: the loop found nothing, `fail` stayed 0, and the gate printed `rite gate OK`.
That is how PR #80 and PR #84 shipped blocking CI gates with no proposal and had to be registered
retroactively by PR #88. [`scripts/validate-spec-rite.py`](../../scripts/validate-spec-rite.py) reads the
**diff** instead, and since #127 it checks **relevance, not existence**. Its three rules, quoted from
the script's docstring:

```
S1 a diff outside openspec/ carries a change, an archive, or a written waiver
S2 the waiver names a reason
S3 the change it carries is ITS change: the diff touches openspec/changes/<id>/ of an active
   change, or the pull request body names one on a `Spec-rite: <id>` line. Until issue #117
   (2026-09-04) the mere existence of any active change registered any diff, and the selftest
   pinned that as a silent case.
```

The repository it checks is the one it is run from, at any depth, or the one `--root <path>` names;
where the script itself lives does not matter, so another repository can call this clone's copy.

So a pull request touching anything outside `openspec/` (beyond the paths the release automation
writes) passes in exactly four ways: the diff touches `openspec/changes/<id>/` of an active change (a
tick in its `tasks.md` counts), or the PR body names an active change on a `Spec-rite: <id>` line, or
the diff archives a change (`openspec/changes/archive/`), or the body carries the written waiver
`Spec-rite: none — <reason>`. An active change that the diff neither touches nor names no longer
registers it — that is the S3 finding. The waiver and the `Spec-rite:` line are authored by whoever
opened the PR, including from a fork, so they are matched as text and never executed. The checkout
runs at `fetch-depth: 0` because a gate with no base revision cannot measure, and a gate that cannot
measure must not approve.

A second gate checks the **content** of the skills themselves.
[`scripts/validate-skills.py`](../../scripts/validate-skills.py) runs thirteen checks over every
`skills/*/SKILL.md` and every `*.md` under its `references/`, recursively — referenced paths exist (C1), cross-skill references name a
real skill (C2), code blocks parse (C3, bash/yaml/json/lua/python), the description states no policy
the body contradicts (C4), every skill states what it was verified against — with a `Probed on
<date>` line whose date could actually be true — or that it does not depend on a tool version (C5),
fence tags match their content
(C6), no generated wrapper is orphaned from a canonical source (C7), no meta section sits in a
`SKILL.md` body where it cannot affect routing (C8), code examples use English identifiers (C9),
the parsed `description` and `compatibility` stay within the Agent Skills limits (C10), every
`references/**/*.md` is reachable from its `SKILL.md` (C11), no path resolves only in a full checkout
of this repository — a sibling's file is cited as `skills/<skill>/references/<file>` and anything
outside `skills/` as a repository URL (C12), and every description says where the skill does *not*
apply (C13). The list is the script's own docstring — run
`grep -E '^  C[0-9]' scripts/validate-skills.py` rather than trusting this paragraph. It reports any
check skipped for want of a tool rather than counting it as a pass.

Because a checker that never fails is not a checker,
[`scripts/selftest-validate-skills.py`](../../scripts/selftest-validate-skills.py) injects one known defect
per check into a throwaway copy of the catalog and asserts each one is detected. Both run in CI.

TSX needs a compiler, so it has its own gate. [`scripts/check-tsx-blocks.py`](../../scripts/check-tsx-blocks.py)
type-checks every `tsx` block without an `// excerpt` marker against the versions pinned in
`scripts/tsx-check/package.json`, and reports the Markdown file and line. Names a block leaves out are
completed only from `scripts/tsx-check/completions.json`; an entry no block needs any more is itself a
finding, and so is a skill that declares a version other than the pinned one. It does not mount
components, and its docstring lists the rest of what it does not cover.

A third gate looks at the repository as a whole, which is the slice the others miss —
`validate-skills.py` walks only `skills/`, the secret scan hunts credentials, the rite gate reads
OpenSpec changes, and the wrapper-sync step diffs generated trees.
[`scripts/validate-repo-hygiene.py`](../../scripts/validate-repo-hygiene.py) runs four checks: **H1** no
compiled Python artifact is tracked; **H2** every `all N` skill count in `README.md`, the marketplace,
the root plugin manifest and every page under `docs/en/` equals `ls skills | wc -l`, and neither those
files nor a plugin manifest carries a parenthetical count with no member list; **H3** every plugin
description names exactly the skills under its tree; **H4** the same for its agents. H1 and H2 exist
because both defects actually shipped — a `.pyc` reached release `2.6.0`, and the published counts
drifted to 27 and 30
against a tree of 32. It carries a `--selftest` mode on the same principle as the skill validator,
and each check states in its own docstring what it does **not** cover.

A fourth gate scans for credentials.
[`scripts/scan-secrets.py`](../../scripts/scan-secrets.py) has two modes on purpose: by default it scans the
**working tree** — every text file git lists, whatever its suffix, dotfiles included — and fails the
build on any credential class: that is the part that can be kept clean, so that is the part that gates.
With `--history` it walks every blob in the full git history and **reports without gating**, because a
secret removed in a later commit is still published and a gate that can never go green is a gate
everyone learns to ignore. A finding names file, line and class and never prints the value, because the
output lands in the CI log. IPv4 addresses are reported as operational detail, never as a build failure.

```bash
python3 scripts/validate-skills.py           # 0 findings expected
python3 scripts/selftest-validate-skills.py  # 27/27 defect classes detected
npm ci --ignore-scripts --prefix scripts/tsx-check && python3 scripts/check-tsx-blocks.py
python3 scripts/scan-secrets.py              # gate: no credentials in the working tree
python3 scripts/scan-secrets.py --history    # audit: what the published history still contains
```

## Board integration

Work arrives through the [backlog automation](SETUP.md#backlog-automation-quickstart-backlog--execute-backlog):
`/backlog <idea>` creates the card on the org Project, `/execute-backlog <n>` drives it through this
rite to a PR (real example: [PR #18](https://github.com/solvelab/ai-skills/pull/18) — proposal,
gates, strict + rite-gate validation, evidence table), and archives the change after the merge.

## Shared Conventions

Process-wide conventions are enforced by the [Spec-Driven Rite](#spec-driven-rite-openspec):
authoring rules live in `openspec/specs/skills-authoring/spec.md`, catalog composition in
`openspec/specs/skills-catalog/spec.md`.

A coding standard that applies across tools and stacks — naming, commit format, error handling,
API design — is **a skill**, not a separate file tree. Skills are what every tool actually loads:
`install.sh` symlinks them into `~/.claude/skills/`, `generate.sh` mirrors them into the Codex,
Cursor and Copilot trees, and `scripts/validate-skills.py` validates their links and code blocks.

`openspec/specs/skills-authoring/spec.md` (*Single canonical home per rule*) governs how such a rule
is placed: it is defined in exactly one skill and referenced by a one-line link everywhere else.
Worked examples in this catalog:

| Cross-cutting rule | Canonical skill |
|---|---|
| Which language identifiers, routes and keys are written in | `skills/code-locale/` |
| Research before asserting; report what could not be found | `skills/verify-before-claiming/` |
| Commit and PR format | `skills/conventional-commit/` |

Reference one from a sibling skill with a single line under its `## See also`, never by restating
it:

```markdown
- `code-locale` — event names and StateBag keys are English even when the repo's prose is not.
```

## Built with

| Tool | Purpose |
|------|---------|
| [Claude Code](https://claude.ai) | AI coding assistant |
| [OpenAI Codex](https://openai.com) | AI coding assistant |
| [Cursor](https://cursor.com) | AI-powered IDE |
| [GitHub Copilot](https://github.com/features/copilot) | AI coding assistant |
| [Bash](https://www.gnu.org/software/bash/) | Install and generate scripts |
