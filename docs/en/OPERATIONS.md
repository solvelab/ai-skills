# Operations

How the catalog is released and kept true: versioning, how a skill is added, and the optional hooks that enforce the maintainer's rite in a Claude Code session. The hooks are the maintainer's own setup (see [Global personal rules](SETUP.md#global-personal-rules-optional-claude-code-only)) and enforce nothing on a pull request from someone who did not wire them.

## Contents

- [Releases & Versioning](#releases--versioning)
- [How to Add a New Skill](#how-to-add-a-new-skill)
- [Enforcing the rite (optional hooks)](#enforcing-the-rite-optional-hooks)
- [The grounding rite (anti-achismo)](#the-grounding-rite-anti-achismo)
- [The locale rite, at the write (English machine layer, measured on the tool call)](#the-locale-rite-at-the-write-english-machine-layer-measured-on-the-tool-call)
- [The locale rite, at the end of the turn (the Stop gate)](#the-locale-rite-at-the-end-of-the-turn-the-stop-gate)

## Releases & Versioning

Releases are **fully automated** by [semantic-release](https://github.com/semantic-release/semantic-release): every push to `master` runs `.github/workflows/ci.yml`, which analyzes the [Conventional Commits](https://www.conventionalcommits.org) since the last tag and, when warranted, cuts a release — no manual steps.

| Commit type | Release |
|-------------|---------|
| `feat:`, `skill:` | minor |
| `fix:`, `refactor:` | patch |
| `BREAKING CHANGE:` footer or `!` | major |
| `docs:`, `chore:` | none |

Each release automatically: bumps `VERSION`, propagates it to `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` (via `scripts/set-version.sh`), regenerates all wrappers, updates `CHANGELOG.md` from the commit messages, commits (`chore(release): X.Y.Z [skip ci]`), tags `vX.Y.Z`, and publishes a GitHub Release with the notes.

| Channel | What you get |
|---------|--------------|
| Claude Code plugin | **Version-pinned** — updates only when `plugin.json` version is bumped by a release |
| `npx skills` / `install.sh` / `update.sh` | Latest `master` |

Each skill also carries its own `metadata.version` in its `SKILL.md` frontmatter — bump it when that skill changes. Repo version = the collection; skill version = the individual contract. The bump is measured, not trusted: [`scripts/validate-skill-version.py`](../../scripts/validate-skill-version.py) diffs every pull request against its base and fails when anything under `skills/<name>/` changed without that skill's version moving up, unless the PR body carries one line `Skill-version: none — <reason>` covering the whole diff. The CI/CD pipeline (`.github/workflows/ci.yml`) validates every pull request and every push to `master` (wrapper sync, version coherence, frontmatter) and cuts releases on `master`.

## How to Add a New Skill

> Skill additions and edits go through the [Spec-Driven Rite](ARCHITECTURE.md#spec-driven-rite-openspec) above —
> `/opsx:propose` first, code after the gates are green.

### 1. Create the canonical skill

```bash
mkdir -p skills/<skill-name>
```

Create `skills/<skill-name>/SKILL.md` — frontmatter + the full instructions in one self-contained file:

```yaml
---
name: my-skill
description: Use this skill when the user asks to [describe the task].
  Triggers include [list keywords and phrases that should activate this skill].
metadata:
  version: 1.0.0
license: MIT
---

[Full skill instructions here — patterns, rules, templates, examples.]
```

- `name` must match the directory name (CI enforces this).
- Put supporting material in `skills/<skill-name>/references/` and point to it with **relative paths** (`references/examples.md`) — never absolute paths, so the skill stays portable.
- Bump `metadata.version` whenever the skill changes. CI measures it (`scripts/validate-skill-version.py`): a pull request that edits `skills/<name>/` without raising that skill's version fails unless its body carries `Skill-version: none — <reason>`.

### 2. Generate the tool wrappers

```bash
./generate.sh
```

This emits the Claude/Codex/Cursor/Copilot wrappers automatically. Commit them together with the skill — CI fails if they're out of sync.

### 3. Release

Commit with a [Conventional Commit](https://www.conventionalcommits.org) message on a branch and open a
pull request — `master` takes no direct push (PR-only, by convention). CI reads the pull request
body: `scripts/validate-spec-rite.py` passes when the checkout carries an active change under
`openspec/changes/<id>/` (the one `/opsx:propose` scaffolded above, committed with the skill) or the
diff archives one, and otherwise only when the body carries a written waiver
`Spec-rite: none — <reason>` — a PR with neither fails with S1. When the diff edits a skill,
`scripts/validate-skill-version.py` also asks for the bump of that skill's `metadata.version`, or a
PR-wide `Skill-version: none — <reason>` line. Write the body from a file:
`gh pr create --fill` takes title and body from the commit message, so a `-m`-only commit opens a
PR with an empty body. The release runs after the merge and does the rest (version bump, changelog,
tag, GitHub Release):

```bash
git commit -m "skill: add my-skill"   # skill:/feat: → minor release once merged into master
git push -u origin backlog/<n>-my-skill
gh pr create --title "skill: add my-skill" --body-file pr.md   # pr.md: `Spec-rite: <id>` (or the waiver); `Skill-version: none — <reason>` only when a skill edit carries no bump
```

### 4. Key guidelines for writing skills

| Guideline | Why |
|-----------|-----|
| Base on real examples | Skills derived from actual code/docs are more useful than generic templates |
| Be specific, not vague | "Use tables for env vars" is better than "format things nicely" |
| Include structure templates | Show the exact skeleton the AI should follow |
| State rules as imperatives | "Always include a troubleshooting section" not "it would be nice to have troubleshooting" |
| Keep it focused | One skill per task type. Don't combine "documentation" and "commit messages" |

## Enforcing the rite (optional hooks)

The rules file states that every code change starts as a backlog item ([`backlog`](../../skills/backlog/) →
[`execute-backlog`](../../skills/execute-backlog/)). A rule in context only works if the assistant notices
it — and the failure mode is specific: a request to *diagnose* something drifts into implementing the
fix, and no new prompt ever arrives to trigger the rite.

Eight hooks under `claude/global/hooks/` close that gap, each on the harness event where its rule can
be measured. This is the complete wiring; every block is optional, and each hook is described below.

```jsonc
// ~/.claude/settings.json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/backlog-rite.py",
            "timeout": 10
          },
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/verify-rite.py",
            "timeout": 10
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/locale-rite.py",
            "timeout": 10
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/board-rite.py",
            "timeout": 15
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/attribution-rite.py",
            "timeout": 10
          }
        ]
      },
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/quality-rite.py",
            "timeout": 10
          }
        ]
      },
      {
        "matcher": "Skill|Write|Edit|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/ui-design-reminder.py",
            "timeout": 10
          }
        ]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit|NotebookEdit",
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/locale-rite.py",
            "timeout": 10
          }
        ]
      }
    ],
    "Stop": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 /home/YOUR_USER/ai-skills/claude/global/hooks/locale-stop-gate.py",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

**The backlog rite.** `claude/global/hooks/backlog-rite.py` is a `UserPromptSubmit` hook: the harness
runs it on every prompt, and its output becomes context for that turn. It **informs, never blocks** —
no tool call is denied, and the user can waive the rite explicitly.

Where the hook finds `openspec/`, the reminder gains one extra sentence naming the spec gate: the
item also becomes an OpenSpec change, validated strict before the first edit outside `openspec/`. It
looks in the working directory and, inside a repository, in every directory above it up to the
repository root — found by walking up to the first `.git`, directory or file, without calling git —
and the nearest one counts, which is how the `openspec` CLI resolves its own root; a subdirectory
does not hide its repository's workflow. At a workspace root (outside any repository, with
repositories as direct subdirectories, hidden ones left out) the one sentence names the children that
carry `openspec/`, and says the change is created and validated in that repository. The sentence is conditional on
purpose — it never fires where no such workflow exists, so the reminder does not teach a step that
does not exist there.

It stays silent for prompts already inside the rite (`/backlog`, `/execute-backlog`, any slash
command), for explicit waivers ("sem backlog", "skip the rite"), and for anything that does not look
like a code change. It persists nothing and needs no credentials. A diagnostic question that
contains a change word — `erro`, `bug`, `falha`/`fail` ("por que o teste falha?") — does fire, on
purpose: the matcher is deliberately generous because a false positive costs one line of context
while a false negative costs traceability, the reminder itself says diagnosis is free, and the hook's
`--selftest` fixes that case as one that fires so a well-meant "fix" cannot revert it unread.

**The board rite.** `claude/global/hooks/board-rite.py` is a `PreToolUse` hook on `Bash`. It denies
creating the branch `backlog/<n>-<slug>` while the Project card of issue `<n>` sits before Ready, and
the denial names the issue, the column and the command that moves the card. The order
Backlog → Ready → In progress was already written in `execute-backlog` and was still skipped: measured
on 2026-12-12, 2096 of 2626 worked cards across 8 boards had no Ready event (issue #270).

It reads the card through [`move-card.py`](../../skills/execute-backlog/references/move-card.py), the script
the skill uses to move it, with one GitHub query per such branch and none for any other command. When
the card cannot be read — no network, no config, issue off the board, a number held in a shell
variable — the command runs and a message says the column was not verified. `BOARD_RITE_MODE=inform`,
exported or prefixed to one command, turns the denial into that message. What it does not see is
declared in its docstring: a branch with another name, one created by a script, and how long the card
stayed in Ready.

**The attribution rite.** `claude/global/hooks/attribution-rite.py` is a `PreToolUse` hook on `Bash`. It denies
a command that publishes (`git commit`, `git tag`, `gh pr`, `gh issue`, `gh release`, `gh api`) when the text
carries an AI signature, and the denial quotes the line and says where it is. It reads the command, the file the
text comes from and the shell scripts the command runs. A text that only talks about the tool passes. A file it
cannot read lets the command run, with a message. `ATTRIBUTION_RITE_MODE=inform`, exported or prefixed to one
command, is for a project whose rules require the use of AI to be declared, after the person said yes. The rule
is in [`conventional-commit`](../../skills/conventional-commit/); what the hook does not see is in its docstring.
Turning the signature off at the source is in [the setup guide](SETUP.md#turn-the-ai-signature-off).

**The quality rite.** `claude/global/hooks/quality-rite.py` is a `PreToolUse` hook on `Bash`. It denies
`gh pr create` from a `backlog/` branch when the text of the pull request has no valid line of the quality score, so
a `git push` in the same command does not run either. The form of the line is judged by
[`quality-gate.py`](../../skills/execute-backlog/references/quality-gate.py). When the hook cannot read the whole text
and finds no valid line in what it read, or cannot load that script, the command runs with a message that the line was
not checked. `QUALITY_RITE_MODE=inform`, exported or prefixed to one command, turns the denial into a message: it is
for a mistake of the hook, only after the person said yes. The hook does not see whether the line is true or is of the
final version, nor a `git push` alone, `gh pr edit`, `gh api`, an MCP tool, a browser or a branch with another name;
the rest is in its docstring. When a change is scored is in
[`quality-gate.md`](../../skills/execute-backlog/references/quality-gate.md).

**The UI design reminder.** `claude/global/hooks/ui-design-reminder.py` is a `PreToolUse` hook on the skill
tool and on file writes. The [`ui-design`](../../skills/ui-design/) skill loads by itself when a request talks about
a screen, and not when the request only names a feature ("a date filter on the list"). On the first write of a
screen file in a session (`.tsx`, `.jsx`, `.vue`, `.svelte`, `.astro`, `.html`, CSS), the hook adds one
reminder to load it. It **informs, never blocks**, and it stays silent after the skill was loaded, for tests,
stories and generated output, and in a project that enables neither the `ai-skills-frontend` plugin nor the full
`ai-skills` bundle and does not carry the skill. It names the skill as that installation loads it
(`ai-skills:ui-design` under the full bundle alone). It leaves one empty file per session in the temporary directory. It does not see a screen written
through Bash, nor a skill loaded by typing its slash command; the rest is in its docstring.

## The grounding rite (anti-achismo)

`claude/global/hooks/verify-rite.py` is the second hook in the `UserPromptSubmit` array above. It
carries the [`verify-before-claiming`](../../skills/verify-before-claiming/) doctrine into context when a
prompt reads as **a guess being caught or research being demanded** — "achismo", "você inventou", "de
onde tirou", "essa flag não existe", "fora do escopo", "don't guess", "cite the source", "that's not
what I asked". Same contract as the backlog hook: informs, never blocks, silent on explicit waivers
("de cabeça", "pode chutar", "from memory is fine").

**What it deliberately does not do.** It fires on *corrections*, not on the guess itself. The moment
worth intercepting is internal to the model — "I am about to write a flag I have not read" — and no
prompt regex can see it. A per-turn preventive matcher was rejected because every plausible signal
list (library, API, flag, version) matches most technical prompts, and a reminder that fires on
every prompt stops being read, which would also degrade the backlog reminder next to it. Preventive
coverage lives in `personal-rules.md` instead, which loads once per session.

**Where enforcement actually happens.** This hook runs in the maintainer's own Claude Code sessions.
It does **not** run in CI, and it does not run for a contributor who clones this repo without wiring
it — it cannot enforce anything on a pull request. The gate that survives an unwired contributor is
`scripts/validate-rite.sh`, which refuses any active OpenSpec change whose `tasks.md` does not open
with an `Evidence & Sources (MANDATORY)` group. The hook makes the guess less likely; CI makes the
missing evidence visible.

## The locale rite, at the write (English machine layer, measured on the tool call)

`claude/global/hooks/locale-rite.py` is the first hook that measures an artifact
instead of matching a prompt. It runs for `Write|Edit|MultiEdit|NotebookEdit` and feeds the written
**path** and the written **content** to
[`check-identifier-locale.py`](../../skills/code-locale/references/check-identifier-locale.py).

- On `PostToolUse`, after the write, it **informs**: the findings, including the advisory
  `en-unknown` question ("is this word English?"), travel in `hookSpecificOutput.additionalContext`,
  not on plain stdout — `PostToolUse` is not one of the events that turn stdout into context
  (`UserPromptSubmit`, `UserPromptExpansion`, `SessionStart` are), so a hook that printed would be
  silently useless. The file is already on disk when it speaks.
- On `PreToolUse`, before the write, with the same matcher (since #137, v2.22.0): there a gating
  finding (`pt-*`, `path-pt-*`) **denies the write** through
  `hookSpecificOutput.permissionDecision: "deny"`, with every finding and the exits in the reason, and
  the file is never written. The event decides the envelope, not the measurement.

Silent when the write is clean. The exits are the ones the `code-locale` skill defines: an inline
`# locale-ok: <reason>` on the line or the line above, the token or path in the repository's
`.identifier-locale-allow`, and `LOCALE_RITE_MODE=inform` in the session's environment (introduced by
#137 for the write gate, read today by the Stop gate below), which turns a deny back into the advisory
for the whole session. The denial names that allowlist by its absolute path: the
`.identifier-locale-allow` the check reads for the written file's repository (the first one at or
above its root), or `<root>/.identifier-locale-allow` when there is none, so the model never extends
a file the check does not read nor creates one that shadows an inherited list. Where the check
itself is missing it exits silently instead of failing, because an absent gate must not present
itself as an error.

Since #179 the same hook measures the **other half** of the rule where a repository asks for it: a
`.code-locale` file at the repository root with `prose: pt-BR` (or `en`), found by walking up from
the written file, switches on
[`check-prose-locale.py`](../../skills/code-locale/references/check-prose-locale.py) — comments and
docstrings with strong evidence of the wrong language are **denied** on `PreToolUse` with the same
exits (the `locale-ok:` line covers the comment's own line too); a Markdown paragraph, or weak
evidence, is advisory on `PostToolUse`. Without the declaration nothing about prose is measured —
this catalog does not declare (README in English, change records in Portuguese), and the skill's
section *Prose follows the repository* says why.

## The locale rite, at the end of the turn (the Stop gate)

The write hooks see the **tool**, not the **result**. Anything written through Bash — a heredoc,
`sed -i`, a script — never passes through them, and the harness's auto mode instructs the assistant
to edit files exactly that way; measured live on 2026-09-05, a heredoc wrote `servico_cliente.py`
with `def buscar_cliente(id_usuario)` and no hook fired (issue #138).

`claude/global/hooks/locale-stop-gate.py` runs on `Stop`, once per turn. It
finds the git work tree the working directory is in, builds the **uncommitted diff** — tracked files
against `HEAD` (or the empty tree in a repository with no commit yet), plus every untracked file the
repository does not ignore, each as an added file — and runs the same check over it in `--diff` mode,
honouring the repository's `.identifier-locale-allow` and the check's vendored-path exclusions
(vendored, empty and binary untracked files are skipped before git is asked). At a workspace root —
outside any work tree, with work trees as direct subdirectories, hidden ones (`~/.oh-my-zsh`) left
out — it does the same for each child,
against that child's own allowlist and `.code-locale`: the findings of every child reach one reason,
each path prefixed with the child's directory, while the allowlist line the reason prints stays
relative to the child, where its `.identifier-locale-allow` is read. The diff's shape is
pinned against `~/.gitconfig`: every call runs with `core.quotePath=false`, `--no-ext-diff`,
`--no-textconv`, `--no-relative` and explicit `a/`/`b/` prefixes, because measured `diff.external`
(difftastic, delta) left the hook silent, `diff.mnemonicPrefix` reported every finding under a
non-existent `w/` path, and the default `core.quotePath` hid a `relatório.py` behind
`"relat\303\263rio.py"` — the very non-ASCII tier the check exists for. A gating finding **blocks the
end of the turn**: the hook answers `{"decision": "block", "reason": …}`
and the reason lists every finding and the three exits. The shape was probed against the installed
bundle (`claude 2.1.261`) rather than read from the docs, whose pages disagree: the bundle reads
`decision`, `reason` and `systemMessage` at the **top level**, and for `Stop` the nested
`hookSpecificOutput` carries only `additionalContext` — anything else nested is dropped without an
error. The probe fragments and the version live in the hook's docstring.

It never loops. The Stop that follows a block arrives with `stop_hook_active: true`; the hook then
returns only a `systemMessage` naming what is still in Portuguese and lets the turn end. The second
turn is the last chance, not a loop — whoever read the reason and did not rename has decided. It
measures only what the turn left uncommitted, so a legacy repository is not judged for what it
already had; a Portuguese file **moved** without an edit is a rename to git and does not fire. Over
`MAX_DIFF_LINES` (4000, shared by the children of a workspace root) the rest is not measured and the
hook **says so** — in the reason when it has findings, and as a block of its own when the measured
part is clean, because an unmeasured tail is not a clean result (measured before the fix: 5000 clean
lines sorting ahead of `servico_cliente.py` left the hook silent). The whole measurement also runs
under one time bound, `TIME_BUDGET` (20 s, below the 30 s the wiring above gives the hook): a
repository it does not reach in time, or leaves partway through its untracked files, is named as not
measured, with the same semantics as the line cap; past `MAX_NAMED_CHILDREN` (10) left-out children
it names the first ten and how many more. A git call that fails, or exceeds its own timeout while
the bound still runs, skips what it was reading without blocking, rather than holding the turn
forever: the diff of one untracked file skips that file alone, and its repository still counts as
measured; any other call skips the whole repository, and the hook is silent when it was the only
one. A call the bound cut short is not that case: its repository is named as not measured.
Silent — no output, exit 0 — outside a git work tree when no direct subdirectory is one either, on
an empty diff, on advisory-only findings, with `LOCALE_RITE_MODE=inform`, and on a payload it cannot
read. Where it measures, it finishes within that bound rather than within a fixed second, because
the cost of a clean repository depends on the filesystem it sits on; the docstring declares the
measured cost and how many children fit in the bound. What it does not see is declared there too: a
file committed inside the same turn, another repository when the working directory is already inside
one, a repository more than one level below a workspace root, and the event's other name
(`SubagentStop`) inside a subagent. So is one side effect of measuring: a child of a workspace
root runs the clean filters its own config and attributes declare (`filter.<x>.clean`), as
`git diff` typed there would; only `core.fsmonitor` is pinned off. Measuring never writes to the
repository: `diff.autoRefreshIndex=false` keeps `git diff` from rewriting the index, so a git killed
at its timeout leaves no `.git/index.lock` behind (#266). Where the work tree root carries
`.code-locale` (#179) the same diff is measured by the prose detector as well: a comment or docstring
in the wrong language blocks in the same reason, a Markdown paragraph is a `systemMessage` that never
blocks, and a declaration the detector cannot read is named in a message rather than silencing the
direction.

**Which layer catches what.** The three layers overlap on purpose; each covers a path the others
cannot see.

- `Write` / `Edit` / `MultiEdit` / `NotebookEdit`
  - Layer that catches it: `locale-rite.py` — on `PreToolUse` (denies) and `PostToolUse` (advisory); where the repository declares `prose:` in `.code-locale`, the prose direction too (#179)
  - Effect: today the finding is **context** after the write; with #137 the write is **denied** and nothing reaches the disk — a comment or docstring in the wrong language included, a Markdown paragraph only as advisory
- Bash — heredoc, `sed -i`, a script, a generator
  - Layer that catches it: `locale-stop-gate.py` on `Stop`; the prose direction too, where `.code-locale` declares it
  - Effect: the **turn does not end** until the diff is clean or waived; a Markdown paragraph in the wrong language is a message, never a block
- another assistant (Codex, Cursor, Copilot), or a human commit
  - Layer that catches it: the per-repository kit of the [`code-locale`](../../skills/code-locale/) skill — pre-commit hook and CI step (issue #139)
  - Effect: the **commit or the pull request** fails

The hooks run only in a Claude Code session that wired them; they enforce nothing on a pull request
from someone who did not. The third row is the layer that survives that.

> Like `personal-rules.md`, this is the **maintainer's** process. Edit the signal lists and the
> reminder text to match yours — both matchers cover Portuguese and English by default.
