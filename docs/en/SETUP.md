# Setup

Skills follow the open [Agent Skills](https://agentskills.io/specification) standard (`skills/<name>/SKILL.md`), so every mainstream install path works — including the [`npx skills`](https://github.com/vercel-labs/skills) CLI of Option A.

## Contents

- [Option A — npx skills (recommended, works with 70+ agents)](#option-a--npx-skills-recommended-works-with-70-agents)
- [Option B — Claude Code plugin marketplace](#option-b--claude-code-plugin-marketplace)
- [Option C — One-line terminal install](#option-c--one-line-terminal-install)
- [Option D — Manual install](#option-d--manual-install)
- [Update](#update)
- [Global personal rules (optional, Claude Code only)](#global-personal-rules-optional-claude-code-only)
- [Backlog Automation Quickstart (/backlog + /execute-backlog)](#backlog-automation-quickstart-backlog--execute-backlog)
- [OpenSpec on a maintainer machine](#openspec-on-a-maintainer-machine)

## Option A — `npx skills` (recommended, works with 70+ agents)

```bash
# Interactive: pick skills and agents
npx skills add solvelab/ai-skills

# Everything, for every detected agent
npx skills add solvelab/ai-skills --all

# Specific skills / specific agents
npx skills add solvelab/ai-skills --skill documentation -a claude-code -a cursor

# Global (user-wide) instead of per-project
npx skills add solvelab/ai-skills --all -g

# Just look at what's available
npx skills add solvelab/ai-skills --list
```

The CLI detects your installed agents (Claude Code, Codex, Cursor, Copilot, and many more) and routes each skill to the right directory.

## Option B — Claude Code plugin marketplace

The marketplace ships **per-domain plugins** so a project enables only coherent sets — plus the
full `ai-skills` bundle for whoever really wants all 42. What each plugin ships. The published
description of each plugin is derived by `generate.sh` from `plugins/<group>/skills/` and checked
against that tree by `scripts/validate-repo-hygiene.py` (H3); this table is **hand-maintained** and
mirrors it — no gate compares it with the tree (H3's declared KNOWN LIMIT), so review it when a skill
changes category:

- `ai-skills-workflow` — `agent-delegation`, `backlog`, `code-locale`, `code-quality`, `conventional-commit`, `execute-backlog`, `lean-code`, `openspec`, `openspec-drivezone`, `terse-response`, `verify-before-claiming`
- `ai-skills-backend` — `backend-resilience`, `log-event-collector`, `observability`, `python-rest-api`
- `ai-skills-testing` — `api-resilience-testing`, `bug-hunter`, `tdd`
- `ai-skills-fivem` — `fivem-fallback`, `fivem-lua`
- `ai-skills-nui` — `fivem-nui-react`
- `ai-skills-frontend` — `react-api-client`, `sprite-animation`, `svg-animation`, `ui-design`
- `ai-skills-game` — `r3f-animation`, `r3f-assets`, `r3f-fundamentals`, `r3f-geometry`, `r3f-interaction`, `r3f-lighting`, `r3f-materials`, `r3f-physics`, `r3f-postprocessing`, `r3f-shaders`
- `ai-skills-assettoserver` — `assettoserver-csp-lua`, `assettoserver-ops`, `assettoserver-plugin`
- `ai-skills-devops` — `helm-migration`, `k8s-tune-resources`
- `ai-skills-docs` — `documentation`
- `ai-skills-tooling` — `claude-statusline`

> **Migration — the AssettoServer skills moved (v3.0.0).** They used to ride in two groups that
> projects install for other reasons. A skill installed through a plugin **cannot be disabled
> individually** (the assistant's per-skill visibility setting does not apply to plugin skills), so a
> group that mixes domains forces every consumer to carry the half it did not ask for. Measured on one
> 31-repository workspace: 30 repositories were loading `assettoserver-ops` and none of them ran
> Assetto Corsa.
>
> | You had | You now also need | Why |
> |---|---|---|
> | `ai-skills-game` for `assettoserver-plugin` / `assettoserver-csp-lua` | `ai-skills-assettoserver` | `game` now ships only the ten `r3f-*` skills |
> | `ai-skills-devops` for `assettoserver-ops` | `ai-skills-assettoserver` | `devops` now ships only Helm and Kubernetes |
> | `ai-skills-game` for React Three Fiber | nothing — same plugin, same name | it just stopped shipping two skills you were not using |
> | `ai-skills-devops` for Helm/Kubernetes | nothing — same plugin, same name | same |
>
> No plugin name changed, so no `enabledPlugins` entry stops matching. What changes is what two of
> them ship.

**B1 — manual**, inside Claude Code:

```
/plugin marketplace add solvelab/ai-skills
/plugin install ai-skills-backend@ai-skills     # or ai-skills-fivem, ai-skills-game, ...
```

**B2 — project auto-install (team distribution)** — commit a `.claude/settings.json` in your
project; anyone opening the repo gets prompted to install the plugin automatically (trust dialog →
one accept, zero manual steps):

```json
{
  "extraKnownMarketplaces": {
    "ai-skills": { "source": { "source": "github", "repo": "solvelab/ai-skills" } }
  },
  "enabledPlugins": {
    "ai-skills-workflow@ai-skills": true,
    "ai-skills-backend@ai-skills": true,
    "ai-skills-testing@ai-skills": true
  }
}
```

Pick the groups that match the project (a FiveM repo takes `ai-skills-fivem`, an R3F game takes
`ai-skills-game`, ...) — dumping all 42 skills into every project is noise, not help.

**B3 — user-level (whole machine)** — same snippet in `~/.claude/settings.json` enables the plugin
for every project on the machine.

Plugin updates are **version-pinned**: you only receive changes when a new release is tagged (see
[Releases & Versioning](OPERATIONS.md#releases--versioning)).

> **Pick ONE method per machine.** Plugin skills are namespaced by plugin — `ai-skills-<group>:<skill>`,
> e.g. `ai-skills-fivem:fivem-lua`; `ai-skills:fivem-lua` only under the full bundle — and don't
> conflict with the symlink install (Option C) — but running both duplicates every skill in
> discovery. On a machine using symlinks, disable a project's auto-install locally with
> `.claude/settings.local.json` setting the same plugin keys to `false`.

## Option C — One-line terminal install

```bash
# Claude Code (default) — symlinks skills into ~/.claude/skills/
curl -sSL https://raw.githubusercontent.com/solvelab/ai-skills/master/install.sh | bash

# OpenAI Codex
curl -sSL https://raw.githubusercontent.com/solvelab/ai-skills/master/install.sh | bash -s -- --tool codex

# All tools
curl -sSL https://raw.githubusercontent.com/solvelab/ai-skills/master/install.sh | bash -s -- --tool all
```

This clones the repo into `~/ai-skills` and, for Claude Code, symlinks each skill into `~/.claude/skills/` (native discovery — no config edits). Use `--legacy` for the old `~/.claude/CLAUDE.md` block instead.

### Codex installation

Both `--tool codex` and `--tool all` require Python 3.7+ and symlink support. They link each
`~/ai-skills/skills/<name>` into `~/.agents/skills/` for native discovery (Codex CLI 0.180.0).
Unrelated skills stay in place. **Review the maintainer's [personal rules](../../claude/global/personal-rules.md)
before installing.** The installer replaces `~/.codex/AGENTS.md` with those portable instructions
and the expanded [terse-response](../../skills/terse-response/SKILL.md) body. It prints the private
`~/.codex/backup-*` directory for each replacement. Unchanged files keep their timestamps.

Edit the sources in your fork. Run `~/.codex/sync-personal-rules` after editing. The clone's
`post-merge` and `post-index-change` hooks run it automatically. A custom `core.hooksPath` can
bypass those hooks. Reinstall after adding skills or updating the installed scripts.

**Optional global commit checks affect every repository.** Run
`bash ~/ai-skills/install.sh --tool codex --git-hooks` to set the global `core.hooksPath`
to `~/.config/git/ai-skills-hooks`. A different global path stops installation. Before
setting a new path, the installer also refuses conditional includes other than an exact
`gitdir` match for the catalog. Git cannot show the hook paths of inactive conditions.
Use the default installation without `--git-hooks` in that case. The dispatcher
runs standard local hooks from the common Git directory and checks the final commit message for
attribution and co-author trailers. Repository-specific hook paths take precedence.

To disable global checks, verify `git config --global --get core.hooksPath` still points to that directory,
then run `git config --global --unset core.hooksPath`. To restore earlier instructions, remove the
two sync links from `~/ai-skills/.git/hooks/`, rename any corresponding `.before-ai-skills` files
back to their original names and move the saved `AGENTS.md` back to `~/.codex/`. Restore a replaced
skill by removing its installed link and moving the saved entry back to `~/.agents/skills/`.

## Option D — Manual install

```bash
# 1. Clone the repository
git clone https://github.com/solvelab/ai-skills.git ~/ai-skills

# 2. Configure your tool (choose one):

# Claude Code — symlink skills for native discovery
mkdir -p ~/.claude/skills
for s in ~/ai-skills/skills/*/; do ln -sfn "${s%/}" ~/.claude/skills/"$(basename "$s")"; done

# OpenAI Codex — review the personal rules in Option C first
bash ~/ai-skills/install.sh --tool codex

# Cursor — copy inline rules into your project
# (each .mdc is self-contained; its references/ links resolve through the repository URL,
# https://github.com/solvelab/ai-skills/tree/master/skills/<name>/references/, so no clone is needed next to it)
cp ~/ai-skills/cursor/rules/*.mdc /path/to/project/.cursor/rules/

# GitHub Copilot — copy instruction files
# (the SKILL.md link and the references/ links both resolve through the repository URL)
cp ~/ai-skills/copilot/instructions/*.instructions.md /path/to/project/.github/instructions/
```

## Update

Pull the latest skills/rules into `~/ai-skills` and regenerate all tool wrappers:

```bash
# One-line (no clone needed)
curl -sSL https://raw.githubusercontent.com/solvelab/ai-skills/master/update.sh | bash

# Or, if already cloned
cd ~/ai-skills && ./update.sh

# Force-sync, discarding any local changes in ~/ai-skills
cd ~/ai-skills && ./update.sh --force
```

`install.sh` also pulls on re-run, but `update.sh` is the dedicated path: fast-forward sync (or `--force` hard-reset), then regenerates all tool wrappers from `skills/`. Claude Code symlinks point into the repo, so a pull is all it takes.

Installed via the **Claude Code plugin**? Update with `/plugin marketplace update ai-skills` — you'll receive changes when a new version is released. Installed via **npx skills**? Re-run `npx skills add solvelab/ai-skills`.

> Global rules (`~/.claude/CLAUDE.md` `@`-includes) load at **session start** — restart your AI tool after updating to apply new rules.

## Global personal rules (optional, Claude Code only)

Beyond skills — which trigger per task — Claude Code also loads a **global rules file** (`~/.claude/CLAUDE.md`) that applies to every conversation. This repo ships an example at `claude/global/personal-rules.md` showing how to keep those rules portable across machines.

> **Note:** `personal-rules.md` contains the **repo maintainer's personal config** (collaboration style, commit conventions). Fork and edit to match your own preferences — do not adopt the defaults blindly.

### How it works

1. Rules live in `claude/global/personal-rules.md` (versioned in this repo).
2. On each machine, `~/.claude/CLAUDE.md` references the file with the `@` directive instead of duplicating its contents:

   ```markdown
   # Global Rules

   @~/ai-skills/claude/global/personal-rules.md
   ```

3. Edit once → `git push` → `git pull` on every other machine. Rules propagate.

### Setup on a new machine

```bash
# 1. Clone this repo (if not already)
git clone https://github.com/solvelab/ai-skills.git ~/ai-skills

# 2. Reference the rules file from your global Claude Code config
mkdir -p ~/.claude
cat >> ~/.claude/CLAUDE.md <<'EOF'
@~/ai-skills/claude/global/personal-rules.md
EOF
```

To customize: edit `~/ai-skills/claude/global/personal-rules.md` (or fork the repo).

### Turn the AI signature off

By default Claude Code asks for a signature in commits and pull requests. The `attribution` key turns it off, in
`~/.claude/settings.json`:

```json
{
  "attribution": {"commit": "", "pr": "", "sessionUrl": false}
}
```

`sessionUrl` is the session link added by web and Remote Control sessions. The key covers commits and pull requests only. Issues, comments and releases depend on the rule above and on the
[attribution hook](OPERATIONS.md#enforcing-the-rite-optional-hooks).

### Windows beside WSL

Claude Code on Windows reads `C:\Users\YOU\.claude\`, never the `~/.claude/` of the WSL, so rules, settings and
hooks wired in the WSL do not reach a session opened on Windows. Repeat there the `attribution` key, and in
`C:\Users\YOU\.claude\CLAUDE.md` the rules you want to hold in it, or the `@` line pointing to a clone on Windows.

## Backlog Automation Quickstart (`/backlog` + `/execute-backlog`)

Turn ideas into GitHub Project items and drive them to merged PRs, from any repo or multi-repo
workspace. One-time setup per machine:

```bash
# 1. Install the skills (any install option works; quickest:)
npx skills add solvelab/ai-skills --skill backlog --skill execute-backlog -g

# 2. GitHub CLI authenticated WITH Projects scopes (once per machine)
gh auth login                                   # if not logged in yet
gh auth refresh -s project,read:project        # Projects v2 requires these extra scopes
```

Then, per project (first run only — a wizard writes the config):

```bash
cd ~/work/my-repo          # or a workspace folder containing several repos of one org
claude
> /backlog add social login authentication
# wizard: detects the org from git remotes → you pick the Project → fields mapped →
# writes .github/backlog.yml (repo mode) or backlog.yml (workspace mode) → commit it
# so every teammate inherits the setup on clone.
```

Daily flow:

- `/backlog <idea>` — analyzes the repo for real context → decides whether the idea is one item or several → drafts a structured issue → has the draft questioned by the `devils-advocate` agent, unless every item is `XS` → **preview for approval** → creates the issue + adds it to the Project with the whole card set: type, parent, blockers and fields (card in **Backlog**)
- `/backlog refine #<n>` — refines the one issue you name as the one to change: shows the difference → **preview for approval** → edits that issue only
- `/execute-backlog <n>` — reads the issue → a parent shows its parts and proposes the next free one, one part per run → completeness gate: gaps, open blockers and another assignee are asked in one message, each with its own answer (card → **Ready**) → spec gate where the repo runs one → implementation plan, questioned by the `devils-advocate` agent at `area` and `full`, for approval (card → **In progress**) → implements on `backlog/<n>-<slug>` following the repo's own rites → tests + validations sized by what the change can reach (`local`, `area` or `full`, shown in the plan), with one complete run before merge → the code scored by the `code-quality-reviewer` agent → the result questioned the same way → PR with `Closes #n` (card → **In review**), which closes the parent too when the last part proved the whole set; where the config binds tiers to models, the plan shows tier, model and effort per slice, each slice goes to an agent and the commands go in batches → the report ends with one question, review and merge or the person reviews; on the yes it merges with checks green (or with none, when the question said why), no open review thread and a mergeable state, then checks the issue closed, the card in **Done**, the release and the spec archive — never merges without that yes, never closes issues
- you answer "review and merge" (or merge it yourself and say so) — issue auto-closes; the board's built-in *Item closed → Done* workflow moves the card to **Done**, and the closing check confirms it, moving the card itself when the workflow did not

**Outside the two commands**, the `devils-advocate` agent also questions an analysis asked to be deep, a decision that is expensive to undo
and an operation on a system in use, before you decide or it runs. The trigger is a rule in your own rules file, as in
[`personal-rules.md`](../../claude/global/personal-rules.md); a project may add moments of its own, small work included. What counts, and what happens
when the open session does not offer the agent, is in [the protocol](../../skills/execute-backlog/references/devils-advocate.md).

**In a repo that runs a spec-driven workflow** (an `openspec/` directory), the two commands carry a
third gate between them. `/backlog` records the verdict in the item — the change that will register
the work, or a waiver written as a line with a reason — and `/execute-backlog` re-checks that verdict
against the real change surface, creates the change, and validates it strict **before** editing
anything outside `openspec/`. Raising a verdict needs no permission; lowering one stops for the user.
The policy is the repo's, in the `spec_rite` key of the backlog config; a repo that carries the
workflow and states no policy is treated as requiring the change. Protocol:
[`spec-rite.md`](../../skills/execute-backlog/references/spec-rite.md).

The item is written in the language your own rules fix for issues; without such a rule, in the one the
repository declares, and then in the language of its README. The language you chat in never decides it.
When the two differ, the preview opens with a summary in yours.

The optional [`execution` key](../../skills/backlog/references/backlog-config.md) of the same config maps the
difficulty tiers `light`, `standard` and `strong` to a model and an effort. With no such key, and no
tier binding in the user's own rules file, the implementation runs in the conversation as before. What
puts a slice in each tier, and when it moves up one, is [`agent-delegation`](../../skills/agent-delegation/SKILL.md).
With the key set, decided commands also leave the conversation: the validations and the closing
commands (push, pull request, card, issue comment) run in batches on the `light` tier. Do not expect a
lower cost yet: in the two real executions compared with an earlier one, before the batches existed, the
routed run cost more, so it stays off by default:
[`research/execution-routing/`](../../research/execution-routing/README.md).

The optional [`quality.minimum_score` key](../../skills/backlog/references/backlog-config.md) sets the lowest score a
change may be sent with; without it, 90. Where the session does not offer the reviewer and no stand-in is possible,
as with the skills installed without their plugin, `/execute-backlog` says there is no score and asks you whether to
go on. The rules are in [the protocol](../../skills/execute-backlog/references/quality-gate.md).

The `backlog` skill also warns, in the preview, when the board is out of the standard it ships
([`check-board.py`](../../skills/backlog/references/check-board.py) shows the full report). It also counts the open cards
that have been in *In progress* or *In review* for more than 7 days and the closed issues outside *Done*; it never moves
them. The [`board_standard: off` key](../../skills/backlog/references/backlog-config.md) turns both warnings off.
With `--apply` the same script corrects the board. It first shows the list of changes and a code, and only
writes when it is run again with `--approve <code>`. It saves a copy of the board, compares the cards before
and after, never deletes anything, and ends with the clicks that only the GitHub screen allows.

Requirements: `gh` ≥ 2.73 with the scopes above, write access to the target repos, and a GitHub
Project v2 in the org/user. Full details live in the skills themselves:
[`skills/backlog/`](../../skills/backlog/SKILL.md) · [`skills/execute-backlog/`](../../skills/execute-backlog/SKILL.md).

## OpenSpec on a maintainer machine

```bash
npm install -g @fission-ai/openspec@1.6.0   # the version the rite gate was measured with
openspec init --tools claude          # generates the /opsx commands into .claude/ (not tracked; ignore it per machine)
```

> `openspec init` also writes six helper skills (`openspec-propose`, `openspec-apply-change`, …) into
> `.claude/skills/`. They are not part of the catalog; the repo `.gitignore` excludes `.claude/` so
> `git add -A` never commits them. That is why `npx skills add ./ --list` in a maintainer checkout
> finds 42 skills against the 36 that `git archive HEAD` ships.

> **Do not install OpenSpec 2.x here.** Its `openspec init` and `openspec update` replace this
> catalog's `skills/openspec/` with a link to the skill OpenSpec ships, without asking (measured with
> 2.4.0). `scripts/validate-rite.sh` refuses to run with it.
