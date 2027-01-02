# Validation — what exists, and how much of it runs

Two questions, in this order: what the repository offers (*Discovery*), and how far this change needs
to be checked (*Check level*).

## Discovery — run what exists, never invent

Order of authority for discovering a repo's checks:

1. **Repo docs**: README/CONTRIBUTING/CLAUDE.md "how to test/build" sections.
2. **CI workflows**: `.github/workflows/*.yml` — the steps CI runs are the ground truth.
3. **Manifests** (fallback):

| Signal | Likely commands |
|---|---|
| `package.json` scripts | `npm test`, `npm run lint`, `npm run build`, `npm run typecheck` (only scripts that exist) |
| `pyproject.toml` / `pytest.ini` / `tests/` | `pytest -q`; `ruff check` if configured |
| `Makefile` | documented targets (`make test`, `make lint`) |
| `go.mod` | `go test ./...`, `go vet ./...` |
| `Cargo.toml` | `cargo test`, `cargo clippy` |
| `*.csproj` / `*.sln` | `dotnet build`, `dotnet test` |
| `.busted` / `*_spec.lua` | `busted` |
| `fxmanifest.lua` (FiveM) | usually no runnable suite — validate pure-Lua modules with busted if present; otherwise state that runtime validation requires the server |

Rules:

- Run only commands the repo itself declares. Nothing discovered → say so explicitly in the
  report; do not silently skip.
- Never run: migrations, deploys, `docker compose up` against shared infra, or anything mutating
  external state — unless the user explicitly asks.
- Failures: fix and re-run; one already present on the base branch follows *Findings during the run*
  (`references/execution-flow.md`). Unfixable within scope → report the exact output and stop for
  direction; never present a red check as green.
- Record each command + outcome (pass/fail/skipped-not-present) for the final evidence summary.

## Check level — how far the checks go

The level comes from **what the change can reach**, never from the number of lines: one line in a public
contract is `full`, and three hundred isolated lines can be `local`.

| Level | The change | Tests | Adversarial review |
|---|---|---|---|
| `local` | isolated: every direct user of it was found and read, the effect ends there, and no shared piece is touched | of the changed files and of whatever uses them directly | in the conversation, only the checklist items that fit, each one named by its title; no agent for this review |
| `area` | behavior changed inside one module, and the effect goes past the direct users or through several files of it | of the module and of whatever depends on it | one, limited to the diff and to the lines of attack that fit |
| `full` | a shared or sensitive piece | every discovered validation | complete |

Changing behavior does not by itself make a change `area`: a fix in one function with one or two callers,
all read, is `local`.

**Always `full`**, however small the diff:

- a public contract: an API, an event, a file format, a command line others call
- access and permissions
- money
- stored data and migrations
- concurrency
- code shared by several modules
- dependencies
- build or pipeline settings

**Deciding it**

1. Decide after the context re-analysis, from the files to change and from who uses them: search for the
   callers, do not assume there are none. In doubt, the higher level. In a workspace, one level per
   repository.
2. Confirm it against the real diff (`git diff --stat <base>`, plus the new files
   in `git status --short`) before the validations run. A diff that
   reached more than planned raises the level.
3. A failure or a confirmed finding outside the area raises it too, during the run.
4. **Raising needs no permission and is reported. Lowering needs the person.**

**Choosing the tests of `local` and `area`**, the first that exists: the project's own command for
affected tests; its folder or naming convention; a search for the tests that use the changed files. With
none of them, the complete suite runs. Never install a tool for this.

**What runs in every level:** checks that are fast and read the whole project, such as lint and type
check, and any check the project's own process makes mandatory. The floor of one runnable check behind
non-trivial logic does not change either (`lean-code`).

**Who questions:** in `area` and `full` a cold reader compares the plan, and later the result, with the request; in `local`, no
one does, unless a standing rule asks for it (`references/devils-advocate.md`). It does not replace the adversarial review, which looks for how the change breaks.

**Who scores the quality:** the `code-quality-reviewer` agent, in the **three** levels, whenever the change has code
(`references/quality-gate.md`). The "no agent" of the `local` row is only about the adversarial review. The order: the
validations, the adversarial review, the quality score, and then the questioning of the result.

**Who reviews:** the depth per level is `bug-hunter`; whether an agent does it in `area` and `full` is
`agent-delegation`. An agent receives the diff, the level and the lines of attack to use.

### One complete run before merge

No level ends without one complete run of the suite on the **final version**:

- **In the pull request pipeline**, when it runs the whole suite: read the workflow and look for the test
  step, its trigger and any path filter. Then read the result, `gh pr checks <n>` (exit status 8 means
  still pending).
- **Here, once**, when the pipeline runs no suite, runs part of it, or cannot be read. In `full`, the
  validations run here anyway: run after the last fix, they are this run, and nothing is repeated.

The report says where it ran. A pipeline still running, or not read, is reported exactly so: "complete
run: pipeline, result not read, the merge waits for it". It is never reported as passed.

### After a fix

Check again only what the fix touched: the check that failed, and the tests of the files it changed. The
complete run comes after the last fix, so repeating the whole set at each one proves nothing more. A
second adversarial review happens only when the fix changed behavior, and it reads the diff of the fix. A fix
made with the pull request open is a new final version: read the pipeline again, or repeat the run made here.

### A check left out is named

The plan, the report and the pull request list each check left out by name, with the reason, and the
checklist items the adversarial review applied, each by its title in `bug-hunter` (*Depth by check level*), with what each one found. "Reviewed here" names nothing. Left out is
not passed, and not "skipped, not present" either.
