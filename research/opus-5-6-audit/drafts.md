# Drafts of the proposed fixes

Eight drafts, in the order to run them: first what can harm a running system, then what every session loads, then the rest.
**None is an issue yet.** The maintainer picks, and each pick goes through `/backlog`. The IDs are explained in
[results.md](results.md#findings).

For every draft: edit `skills/` and never `plugins/`, which `generate.sh` writes; raise the `metadata.version` of each skill
touched; and register an OpenSpec change where behavior changes.

**Needs no issue:** run `claude update` on each machine. On 2.1.346 the tiers `opus` and `sonnet` run the previous models.

## 1. Fix the examples and commands that can harm a running system

**Goal:** following a skill to the letter never reverts, repeats or hides something in production.

**Scope:** `P1`, `P2`, `P3`, `P4`, `P5`, `P6`, in `k8s-tune-resources`, `fivem-fallback`, `backend-resilience` and `log-event-collector`.
Out of scope: the existing gates of these skills, which stay.

**Acceptance criteria:**

- [ ] The rollback of `k8s-tune-resources` reverts only the commits that the run made, by id. Run in throwaway repositories, a
      repository with no change keeps its last commit.
- [ ] The HTTP client of `fivem-fallback` sends a write once, unless it carries an idempotency key. Retries have a jittered wait
      and a total deadline.
- [ ] The Consul reference has a single-flight guard and a jittered fail-TTL. With 200 callers at once and the service down,
      one reaches it.
- [ ] `backend-resilience` and `observability` say the same about readiness.
- [ ] The log collector reads bytes, and an event whose dispatch failed is sent again after a restart.

## 2. Stop applying the terse register by default

**Goal:** chat replies on Opus 5.6 come in complete sentences, and the short register is there for when it is asked for.

**Scope:** `M1`. Remove the *Terse Response* block and its import from `claude/global/personal-rules.md`. In `terse-response`,
record what this audit measured. Out of scope: removing the skill.

**Decision for the maintainer:** the register is a personal preference. Keeping it is valid: it gives replies 19% shorter, and a
blind reader preferred the others in 10 of 12 pairs.

**Acceptance criteria:**

- [ ] A new session with the rules file answers with articles and connectives.
- [ ] "terse mode" still turns the register on, and "normal mode" still turns it off.
- [ ] The skill cites the numbers, with their date, model and limits.

## 3. Make the tier rules true for the current models

**Goal:** the rules file names no retired daily model, and says which client the tiers need.

**Scope:** `M2` and `M3`, in the *Model & Effort Tiering* section of `claude/global/personal-rules.md`. Out of scope: the effort of
each tier.

**Acceptance criteria:**

- [ ] The section names families or tiers, not versions that expire.
- [ ] It states the minimum Claude Code version for the current models, with the source.
- [ ] A cell per alias on the client in use answers with the intended model.

## 4. Remove the contradictions between the workflow skills

**Goal:** at each point of the backlog flow, one rule applies and it can be followed.

**Scope:** `W1`, `W2`, `W3`, `W4`, `W5`, `W6`, `W7`, `W8`, `W9`, in `execute-backlog`, `backlog`, `code-locale`, `conventional-commit` and `openspec-drivezone`, with the
template of the `skills-rite` schema. Also the three unneeded stops. Out of scope: removing any gate.

**Decisions for the maintainer:**

- `W1`: may `backlog` edit an existing issue when it is the one named, or does it refine it with a comment?
- `W3`: does a term outside the Glossary always stop, or is an inline `locale-ok` reason enough?

**Acceptance criteria:**

- [ ] "Refine first" leads to a step that `backlog` can do.
- [ ] The gaps, the blockers and the assignee of step 3 come in one message, and each still needs its answer.
- [ ] A box disproved and a criterion rewritten during the run enter the question of the gap gate.
- [ ] The setup wizard shows the board state in one line, and offers the correction only after the item exists.
- [ ] An unknown option leaves the field empty and appears in the preview.
- [ ] `code-locale` says that the hook denies before the write and informs after it.
- [ ] `conventional-commit` accepts a message file, and says nothing false about this repository.
- [ ] The archive comes after the merge in every text.

## 5. Align the reference code of the backend and game skills

**Goal:** each reference does what its `SKILL.md` asks.

**Scope:** `R1`, `R2`, `R3`, `R4`, `R5`, `R6`, `R7`, `R8`, `R9`, `R10`, in `assettoserver-plugin`, `assettoserver-ops`, `fivem-lua`, `fivem-fallback`, `fivem-nui-react`,
`helm-migration` and `python-rest-api`.

**Decision for the maintainer:** `R2`, whether the plugin build carries a fallback framework version.

**Acceptance criteria:**

- [ ] Each pair of texts quoted in the findings says the same thing.
- [ ] The API reference, run as written, returns the codes and the body its `SKILL.md` lists.
- [ ] The missing boot entry of `fivem-lua` was tried on a server, and the text says what happened.

## 6. Fix the wrong examples of the three.js skills

**Goal:** the example code works when it is copied.

**Scope:** `G1`, `G2`, `G3`, `G4`, `G5`, `G6`, `G7`, `G8`, `G9`, `G10`, `G11`, in `r3f-animation`, `r3f-physics`, `r3f-fundamentals`, `r3f-shaders`, `r3f-geometry` and
`r3f-interaction`. Out of scope: trimming, which has no evidence yet.

**Decision for the maintainer:** `G5`, whether `r3f-physics` covers character controllers or stops promising them.

**Acceptance criteria:**

- [ ] The walk cycle takes about 1.14 s, and the hips move.
- [ ] A body under a constant force accelerates evenly, in a physics step test.
- [ ] The frame counter shows the real frame rate, and the rim effect does not change when the camera turns in place.
- [ ] The TSX check of the pipeline passes.

## 7. Correct the documentation rules and the small ones

**Goal:** a page can meet every rule of `documentation` at once, and the other texts state what is true.

**Scope:** `D1`, `D2`, `D3`, `D4`, `D5`, `D6`, `D7`, `D8`, `D9`, `D10`, `D11` and `M4`, in `documentation`, `sprite-animation`, `svg-animation`, `claude-statusline`, `bug-hunter` and
`api-resilience-testing`. Out of scope: the prices of `claude-statusline` (#409).

**Decisions for the maintainer:**

- `D3`: does a README over 100 lines carry an index?
- `D7`: does every document name an owner?

**Acceptance criteria:**

- [ ] The structure checker accepts English and Portuguese field names, with a test for each.
- [ ] The owned tables can be told apart in the templates.
- [ ] The height check of `sprite-animation` fails on a seated figure as tall as a standing one.
- [ ] The empty case of `claude-statusline`, run as written, gives the output shown.
- [ ] `api-resilience-testing` writes the summary only when asked.

## 8. Measure the strong tier at medium

**Goal:** know whether `strong` can start at `medium`, where the documentation says to start.

**Scope:** paired runs of real `strong` slices at `medium` and `high`, on Claude Code 2.1.354 or later. The task of this audit was
too easy to tell the levels apart. Out of scope: changing the tier before the result.

**Acceptance criteria:**

- [ ] The decision rule and the spending limit are written before the first paid run.
- [ ] The slices are hard enough for at least one level to miss something.
- [ ] The result gives defects found, tokens and cost for each level, and one recommendation.
