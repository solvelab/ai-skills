---
name: conventional-commit
description: >-
  Format every git commit message using Conventional Commits (type(scope) plus short description)
  prefixed with a gitmoji icon matching the type. Use whenever creating a commit, amending a commit, or
  writing a commit message via /commit, heredoc, -m flag, or any skill — and when opening or editing a
  pull request (gh pr create, PR title, PR body, PR description). Never include any AI attribution or
  co-author reference in a commit, PR, issue, comment, review, tag or release. Do NOT use for naming
  identifiers or deciding the language of code (that is `code-locale`), nor for creating backlog
  items (that is `backlog`).
metadata:
  author: solvelab
  version: 1.4.0
  category: git
license: MIT
compatibility: Works in any environment with git access.
---

# conventional-commit

> **Verified against**: `semantic-release 25` · `conventional-changelog-conventionalcommits 8` ·
> `@semantic-release/commit-analyzer` with the `headerPattern` in this repository's
> `.releaserc.json` (`^(?:[^\w\s]+\s+)?(\w+)(?:\((.*)\))?!?: (.*)$`, which lets the gitmoji prefix
> through). Probed on 2026-09-05 against the release history: `✨ feat(code-locale): …` (b1f527f)
> cut `v2.24.0`, `✨ feat(hooks): …` (69aaf73) cut `v2.23.0` and `✨ feat(hooks): …` (49c44d0) cut
> `v2.22.0`, all on that date. The message format itself is a convention with no tool version; the
> pin covers the release tooling that parses it. Probed on 2026-12-12 with `semantic-release 25.0.9`
> and `commit-analyzer 13.0.1`: twenty messages through this repository's configuration, for the
> breaking-change rules below.

Every commit message must follow **Conventional Commits**, prefixed with a **gitmoji icon** matching
the type.

## Format

```
<icon> <type>(<optional scope>): <short description in the imperative>

<optional body explaining the "why", not the "what">
```

- Subject line language follows the repo's existing convention — check `git log` and match it. The **code** the
  commit carries is English regardless, and so is the `scope`, which names a module (`code-locale`).
- Imperative mood, no trailing period.
- Scope is optional but encouraged when the change is localized to a module/folder.
- Body only when the "why" isn't obvious from the diff or subject.

## Type → icon mapping

| Type | Icon | Use | Cuts a release? |
|---|---|---|---|
| `feat` | ✨ | new functionality | **minor** |
| `fix` | 🐛 | bug fix | **patch** |
| `perf` | ⚡ | performance | **patch** |
| `refactor` | ♻️ | refactoring without behavior change | depends on config |
| `docs` | 📝 | documentation | no |
| `chore` | 🧹 | maintenance tasks, configs, deps | no |
| `test` | ✅ | tests | no |
| `style` | 🎨 | formatting, style, no logic change | no |
| `ci` | 👷 | CI/CD | no |
| `build` | 📦 | build system, dependencies | no |
| `revert` | ⏪ | revert a previous commit | no |
| `security` | 🔒 | security fixes | **no — see below** |

Any type plus `!` (or a `BREAKING CHANGE:` footer) is a **major**, regardless of the row above —
under the preset alone. A repo that customizes the release tooling can break this silently; its
`.releaserc.json` needs both:

- `{ "breaking": true, "release": "major" }` in `releaseRules`. A custom rule that matches the type
  wins over the default major, so without it a breaking `skill` is a minor and a breaking `docs` is
  nothing. Measured here: `✨ skill(documentation)!` with a `BREAKING CHANGE:` footer cut v3.5.0.
- a `breakingHeaderPattern` beside an emoji-tolerant `headerPattern`. The preset's own pattern does
  not accept the prefix, so `✨ feat!: …` with no footer reads as a plain minor.

When the change doesn't cleanly fit one type (e.g. multiple concerns), pick the dominant one — don't
stack icons.

### The release column is a trap for two types

Under the `conventionalcommits` preset, **only `feat`, `fix` and `perf` cut a release** unless the
repo overrides it in `releaseRules`. Two consequences worth memorising:

- **`security` ships nothing.** It is not a preset type, so a `🔒 security(auth): rotate leaked
  token` commit produces no release and no changelog entry — the fix sits on the default branch
  unreleased. Type a shippable security fix as **`fix`** and put the emphasis in the scope or body:
  `🔒 fix(auth): rotate leaked service token`. Keep `security` only for changes that genuinely must
  not trigger a release.
- **`ci`, `test`, `build`, `style`, `revert` ship nothing either** — except a message in the form
  `git revert` writes (`Revert "…"` plus `This reverts commit <sha>.`), which cuts a **patch**. That
  is usually right, but it means a change that users depend on must not be typed `ci` for tidiness.

Verified in this repo: `🐛 fix(r3f): …` cut v2.0.1, while `✅ ci(skills): …` and
`📝 docs(openspec): …` cut nothing (2026-08-06).

### Repo-specific types override the defaults

A repo can add types and change release levels in `.releaserc.json` → `releaseRules`. **Read that
file before assuming.** In this catalog, for example:

| Repo rule | Effect |
|---|---|
| `refactor` | patch (preset default would be none) |
| `skill` | **minor** — a catalog-specific type for adding or reworking a skill |
| `docs`, `chore` | explicitly none |

The gitmoji prefix is optional as far as the release tooling is concerned — this repo's
`headerPattern` (`^(?:[^\w\s]+\s+)?(\w+)…`) skips a leading non-word prefix — but it is
mandatory by this convention. Never let the emoji *replace* the type.

## Hard rules

- **NEVER** include any AI attribution or reference to AI authorship in anything published — not in
  commit messages, not in **pull request titles, bodies, or descriptions**, and not in **issues,
  comments, reviews, tags or releases**, in public and private repositories. This is non-negotiable;
  the only case that stops to ask is the last one below. Specifically forbidden anywhere:
  - `Co-Authored-By: Claude` (or any AI/model-name variant, or `<noreply@anthropic.com>`).
  - Trailer or footer lines like `🤖 Generated with Claude Code`, "Generated with", "Created by
    Claude", "Made with AI", "written by an AI agent", or any wording stating that the text or the
    code was produced by Claude, Anthropic, or any other AI tool.
  - Applies to new commits, amends, rebases, squashes, `gh pr create`/`gh pr edit`, `gh issue`, `gh release`, and templates
    — via any skill, heredoc, `-m`/`--body`/`--body-file` flag, or default tool boilerplate. If a
    default PR body template appends such a line, strip it before submitting.
  - **Rationale:** the work is a human–AI interaction where the human is the author and idealizer; AI
    is a tool. What is published must not attribute authorship to the AI.
  - **A project whose rules require the use of AI to be declared:** stop and ask the person before
    publishing. Never add the line, nor hide the use, on your own.
  - The hook [`attribution-rite.py`](https://github.com/solvelab/ai-skills/blob/master/claude/global/hooks/attribution-rite.py)
    denies the command that would break this rule.
- Pass the message with `git commit -F <file>` or with the quoted heredoc
  `git commit -m "$(cat <<'EOF' ... EOF)"`, never inline in double quotes: the shell would expand what is
  in it. A command batch takes the file (`agent-delegation`).
- Only stage files relevant to the change being committed — never `git add -A`/`git add .` blindly.
- Prefer new commits over `--amend` unless the user explicitly asks to amend.

## Examples

```
✨ feat(auth): adiciona login via OAuth2

🐛 fix(api): corrige timeout em requisições concorrentes

♻️ refactor(rogue): divide deploy-resources.sh em scripts por contexto

deploy-resources.sh vira roteador fino que despacha para scripts/<folder>.sh,
permitindo adicionar novas pastas sem editar o roteador.
```
