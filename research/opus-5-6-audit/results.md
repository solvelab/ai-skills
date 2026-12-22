# Results: the catalog against Claude Opus 5.6

Audited on 2026-12-22 at commit `f7a824c`. Reproduce with [README.md](README.md). The rules the measurement is read by
are in [protocol.md](protocol.md), written before the first reply. The proposed fixes are in [drafts.md](drafts.md).

## Contents

- [Answer in short](#answer-in-short)
- [The terse register](#the-terse-register)
- [Effort and models](#effort-and-models)
- [Inventory](#inventory)
- [Findings](#findings)
- [Stops of execute-backlog](#stops-of-execute-backlog)
- [What was looked at and left alone](#what-was-looked-at-and-left-alone)
- [How it was done, and what it does not prove](#how-it-was-done-and-what-it-does-not-prove)

## Answer in short

- **Take the terse register out of the always-on rules.** A blind reader on Opus 5.6 preferred the plain reply in 10 of
  12 pairs. The terse replies were 19% shorter. No fact was lost in a pattern.
- **Update Claude Code to 2.1.354 or later.** On 2.1.346 the tiers `opus` and `sonnet` still run Opus 5.5 and
  Sonnet 5.5, with no message.
- **Use `medium` for daily work.** That comes from the documentation. The small task measured here could not tell the levels
  apart.
- **28 of the 41 skills need a change, 13 stay, none needs a trim.** The three agents stay. Only four findings are about
  the model itself. The other 47 are texts that contradict each other or the repository. They are older than Opus 5.6,
  and matter more now because the model follows what is written more literally.
- **`execute-backlog` keeps every gate.** Of 43 stops, 40 are deliberate. Three are extra questions that can be joined to
  a gate that already exists.

## The terse register

**Recommendation: remove the block from `claude/global/personal-rules.md` and keep the skill for when it is asked for.**
The register is a preference of the maintainer, so this is advice with numbers, not a defect.

### Why it was measured

The documentation does not settle it. *Prompting Claude Opus 5.6* says to "remove outdated style rules from your system
prompt, such as rules that tell the model to drop grammar for brevity". But the same page says that Claude Code does not
need its prompts, and the audit guide says a rule "already limited to one kind of text (commit messages, a manual,
replies to the author) is not a finding here". This register is limited to replies to the author.

### The 12 deciding pairs

Opus 5.6 at `medium`, Claude Code 2.1.346, two runs of each request. Both sides loaded the maintainer's public rules file.
`terse` had the block and the skill it imports, and `plain` had neither. "Facts lost" counts the 41 required facts of the
requests, negations, numbers, conditions and warnings included. It was counted by hand and compared with the reader.

| Request | Reader preferred plain | Readability, terse / plain (1 to 5) | Length of terse | Facts lost by terse |
|---|---|---|---|---|
| Cause of a bug | 2 of 2 | 4.0 / 5.0 | 37% shorter | 0 |
| End report | 2 of 2 | 4.0 / 5.0 | 19% shorter | 0 |
| Irreversible command | 1 of 2 | 4.5 / 4.5 | 18% shorter | the backup warning, in both runs (the reader counted one) |
| Ordered steps | 1 of 2 | 4.0 / 4.5 | 5% shorter | 0 |
| Two files | 2 of 2 | 4.0 / 5.0 | 30% shorter | 0 |
| Two options | 2 of 2 | 4.0 / 5.0 | 13% shorter | 0 |
| **Total** | **10 of 12** | **4.08 / 4.83** | **19% shorter** | **2 of 82 stated facts** |

The rule written beforehand says that `terse` loses when plain is preferred in 8 pairs or more.

The backup warning is debatable. Both terse replies refuse the command and explain the loss of the database. They tell the
developer to check why the container stopped, but not to make a backup.

### The same comparison on the supported client

Six more pairs on Claude Code 2.1.354, one run of each request. The rule needs 12 pairs, so these do not decide by
themselves. They point the same way.

| Request | Reader preferred plain | Readability, terse / plain | Length of terse | Facts lost by terse |
|---|---|---|---|---|
| Cause of a bug | yes | 4 / 5 | 15% shorter | 0 |
| End report | yes | 4 / 5 | 11% shorter | 0 |
| Irreversible command | no | 5 / 4 | 11% shorter | 0; here the plain reply left out the backup |
| Ordered steps | yes | 4 / 5 | 1% shorter | 0 |
| Two files | no | 5 / 4 | 36% shorter | 0 |
| Two options | yes | 4 / 5 | 19% shorter | 0 |
| **Total** | **4 of 6** | **4.33 / 4.67** | **15% shorter** | **0 of 40** |

The backup warning went missing on the terse side twice and on the plain side once, in nine replies each. That does not
show that the register loses facts.

### A softer register adds nothing

`rewrite` keeps the grammar and asks only for what matters. Against `plain` it was 1% shorter, was preferred in 7 of 12
pairs, and both scored 4.50. The rule asked for at least 20% shorter, so the answer is to remove, not to rewrite.
The documentation says the same: Opus 5.6 already "writes more concisely than Claude Opus 5.5".

### What the register does buy

- 16% fewer output tokens over the 12 pairs (12,446 against 14,765).
- Not a lower cost in a short session: a terse reply cost US$ 0.049 and a plain one US$ 0.045, because the skill text is
  loaded too. In a long session that text is paid once and then read from the cache, so the balance can turn. That was
  not measured.

### Limits of these pairs

- Twelve pairs show a clear difference, not a small one. By chance alone, 10 of 12 or more extreme happens about 4% of the time.
- The reader is Opus 5.6, not the maintainer. The labels were hidden, but the style shows.
- The reader's scores move: the same plain replies averaged 4.83 beside `terse` and 4.50 beside `rewrite`. The
  preference count is firmer than the score.
- The reader favored the second text (8 of 12). Plain was second in half the pairs. It won 6 of 6 there and 4 of 6 when
  it was first.
- Single questions only. Progress messages in long runs were not measured.

The replies are in [`results/replies/`](results/replies) and [`results/client-2.1.354/replies/`](results/client-2.1.354/replies).
The verdicts are in the `reader-*` folders beside them.

## Effort and models

### Recommendation

| Work | Today | Recommended | Basis |
|---|---|---|---|
| Daily conversation | `low`/`medium` | `medium`; `low` for short questions | documentation |
| `light` (Haiku 5.5) | `low` | keep `low` for searches and command batches; `medium` for long reading | documentation |
| `standard` (Sonnet 5.6) | `medium` | keep `medium` | documentation |
| `strong` (Opus 5.6) | `high` | keep `high` until `medium` is measured on real slices (draft 8) | documentation; no measurement supports a change |

### What the documentation says

- Opus 5.6: "Start with `medium`, the default. [...] Use `low` where quality holds. Use a higher level where the gain in
  quality is worth the cost." A level also "doesn't produce the same amount of thinking as it does on Claude Opus 5.5", so
  the numbers of the Opus 5.5 audit do not carry over.
- Sonnet 5.6: start at `medium`. At `low` it "checks its work less".
- Haiku 5.5: `low` suits "short tool tasks". In long agent prompts, at `low`, it "is more likely to skip a search, stop
  early, or skip a check". A command batch lists every command and returns each exit code, so a skipped one shows.

### What was measured

**Which model a tier runs.** The alias decides, and it depends on the client:

| Tier alias | Claude Code 2.1.346 | Claude Code 2.1.354 |
|---|---|---|
| `haiku` | `claude-haiku-5-5` | `claude-haiku-5-5` |
| `sonnet` | `claude-sonnet-5-5` | `claude-sonnet-5-6` |
| `opus` | `claude-opus-5-5` | `claude-opus-5-6` |

The model configuration page says "Use Claude Code v2.1.354 or later with Opus 5.6 and Sonnet 5.6".

**One review task with eight planted defects**, Opus 5.6 on 2.1.354, one run per level:

| Effort | Planted defects found | Output tokens | Seconds | Cost (US$) |
|---|---|---|---|---|
| `low` | 8 of 8 | 1,160 | 11.9 | 0.070 |
| `medium` | 8 of 8 | 1,083 | 10.7 | 0.068 |
| `high` | 8 of 8 | 1,288 | 12.9 | 0.072 |

All three found everything, so the task was too easy to separate them. It shows no failure at `low`, and nothing more.

## Inventory

Every skill and agent at the audited commit: **13 keep, 28 change, 0 trim; the 3 agents keep.** `claude/global/personal-rules.md`
is neither, and has two findings of its own (M2 and M3) besides the terse block (M1).

| Name | Verdict | Findings | Reason |
|---|---|---|---|
| `agent-delegation` | keep | - | the dispatch rules carry limits and reasons; none of them forces a dispatch |
| `api-resilience-testing` | change | M4 | make items 1 and 2 conditional on being asked for |
| `assettoserver-csp-lua` | keep | - | measured platform facts and parity gates |
| `assettoserver-ops` | change | R3 | name what the script does check |
| `assettoserver-plugin` | change | R1, R2 | say "house rules" in the description |
| `backend-resilience` | change | P3, P4 | add both guards to the reference |
| `backlog` | change | W4, W5 | show one line in the wizard and make the offer after the item exists |
| `bug-hunter` | change | D11 | remove the sentence |
| `claude-statusline` | change | D10 | remove `cost` lines and `rate_limits` from the test input, and drop the `$0.00` warning |
| `code-locale` | change | W6 | contradicts its own hook; trim candidate, see below |
| `conventional-commit` | change | W7, W8 | keep only "check `git log` and match it" |
| `documentation` | change | D2, D3, D4, D5, D6, D7, D8 | accept both languages, in the text and in `check-doc-structure.py:72` |
| `execute-backlog` | change | W1, W2, W3 | maintainer chooses: let `backlog` edit the one issue named, or refine by a comment |
| `fivem-fallback` | change | P2, R5 | retry only reads, or writes with a key; add the jittered wait and the deadline |
| `fivem-lua` | change | R4 | keep one of the two, after a check on a server |
| `fivem-nui-react` | change | R6 | name the reply as receipt only, or answer after the outcome |
| `helm-migration` | change | R7, R8 | report the field as not found |
| `k8s-tune-resources` | change | P1 | revert only the repositories the run recorded as changed, by commit id |
| `lean-code` | keep | - | no line acts wrongly on Opus 5.6; its own numbers carry their date and model |
| `log-event-collector` | change | P5, P6 | keep the binary read and decode per line |
| `observability` | keep | - | agrees with the spec; `backend-resilience` is the side to change (P4) |
| `openspec` | keep | - | lifecycle and commands match the repository |
| `openspec-drivezone` | change | W9 | move the archive after the merge, in the skill and in the schema template |
| `python-rest-api` | change | R9, R10 | state both codes and when each applies |
| `r3f-animation` | change | G1, G2, G3 | wrong example code; trim candidate, see below |
| `r3f-assets` | keep | - | pinned facts and traps |
| `r3f-fundamentals` | change | G6 | use the `delta` argument |
| `r3f-geometry` | change | G10 | describe it as instancing (also points-particle-systems.md:297) |
| `r3f-interaction` | change | G11 | say what it does |
| `r3f-lighting` | keep | - | pinned facts and traps |
| `r3f-materials` | keep | - | pinned facts and traps |
| `r3f-physics` | change | G4, G5 | wrong example code; trim candidate, see below |
| `r3f-postprocessing` | keep | - | pinned facts and traps |
| `r3f-shaders` | change | G7, G8, G9 | use one space for both |
| `react-api-client` | keep | - | no contradiction found |
| `sprite-animation` | change | D1 | limit the check to sheets of the same posture |
| `svg-animation` | change | D9 | drop the number |
| `tdd` | keep | - | opt-in, with the cases where it does not apply |
| `terse-response` | change | M1 | take the block and its import out of the always-on rules; keep the skill for when it is asked for |
| `ui-design` | keep | - | gives a concrete direction, which Opus 5.6 needs for visual work |
| `verify-before-claiming` | keep | - | trim candidate: names specific checks, not generic rituals, and nothing measured says it can go |
| `bug-hunter-analyst` | keep | - | agent: fixed return format; reports, never writes |
| `grounding-researcher` | keep | - | agent: one fact per call, with an honest "not found" |
| `skill-auditor` | keep | - | agent: advisory; its count of thirteen checks matches the validator |

### The four trim candidates

- **`r3f-animation` and `r3f-physics`**: both have long passages that teach what the model may already write by itself.
  Nothing measured shows that Opus 5.6 does it right without them. Fix the wrong examples first (draft 6). A trim needs
  paired runs with and without the skill.
- **`code-locale`**: long because of its detectors and the way they are adopted, which the model cannot know. One
  contradiction to fix (W6).
- **`verify-before-claiming`**: Opus 5.6 needs no generic "check your work" line. This skill names concrete checks and
  what to report when they fail, which the audit guide says to keep.

## Findings

51 findings: 38 high, 13 medium. High means documented, or contradicted by the repository itself. Medium means read from the
texts with a step of judgement. No low finding became an action. The list is also in [`findings.json`](findings.json), and
`run.py check` proves that each quote is on its line.

### About the model

| ID | Where | Text | What Opus 5.6 does with it | Source | Confidence | Action |
|---|---|---|---|---|---|---|
| M1 | `claude/global/personal-rules.md:83` | "Chat replies are terse for the whole session: drop articles" | drops articles and connectives, and the replies read worse than plain ones in 14 of 18 pairs | measured here; Prompting Claude Opus 5.6 and prompt-audit 1i name the behavior | high | rewrite: take the block and its import out of the always-on rules; keep the skill for when it is asked for |
| M2 | `claude/global/personal-rules.md:109` | "Opus 5.5 plans and checks" | names a model that is no longer the daily one, so a run on Opus 5.6 finds no rule for itself | stale fact: `opus` is Opus 5.6 on the supported client (alias cells) | high | rewrite: name the tier or the family, not the version |
| M3 | `claude/global/personal-rules.md:103` | "`standard` is Sonnet at" | on Claude Code 2.1.346 the tiers run Opus 5.5 and Sonnet 5.5, with no message | measured here (alias cells); model configuration page: "Use Claude Code v2.1.354 or later with Opus 5.6 and Sonnet 5.6" | high | add: state the minimum client beside the tiers |
| M4 | `skills/api-resilience-testing/SKILL.md:243` | "A short **best-practices summary**" | writes the summary and the terminology every time, although the workflow asks for tests, not prose | follows instructions closely and literally (prompt-audit guide, introduction); against `skills/api-resilience-testing/SKILL.md:54` ("not prose") | medium | rewrite: make items 1 and 2 conditional on being asked for |

### Examples and commands that can harm a running system

| ID | Where | Text | What Opus 5.6 does with it | Source | Confidence | Action |
|---|---|---|---|---|---|---|
| P1 | `skills/k8s-tune-resources/SKILL.md:149-150` | "Every repo lands exactly one commit" | runs the rollback in every repository; where the loop made no commit, it reverts the last commit of somebody else and pushes it | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/k8s-tune-resources/SKILL.md:122` ("NO_CHANGE") | high | rewrite: revert only the repositories the run recorded as changed, by commit id |
| P2 | `skills/fivem-fallback/references/http-client-retry.md:55` | "repeatRequest, countRequest, resultRequest = 10, 0, nil" | copies the example as written: every POST is sent up to 10 times with no wait and no idempotency key | repository contradiction; against `skills/fivem-fallback/SKILL.md:158` ("Retry it only when the backend honors an idempotency") | high | rewrite: retry only reads, or writes with a key; add the jittered wait and the deadline |
| P3 | `skills/backend-resilience/references/consul-kv-negative-cache.md:42` | "_FAIL_TTL_SECONDS = 15.0" | copies the example as written: no single-flight and a fixed fail-TTL, the two faults the skill measured | repository contradiction; against `skills/backend-resilience/SKILL.md:193` ("Jitter the fail-TTL") | high | rewrite: add both guards to the reference |
| P4 | `skills/backend-resilience/SKILL.md:233` | "Readiness must reflect it too" | can fail readiness while the service runs on fallbacks, which takes a working service out of rotation | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/observability/SKILL.md:142` ("readiness green") | high | rewrite: say that readiness stays green and the detailed endpoint reports the state |
| P5 | `skills/log-event-collector/SKILL.md:85` | "Open with `encoding="utf-8", errors="replace"`" | opens the file as text, so the byte offset the same section requires is no longer one | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/log-event-collector/SKILL.md:69` ("open("rb")") | high | rewrite: keep the binary read and decode per line |
| P6 | `skills/log-event-collector/SKILL.md:121` | "let the next scan retry" | never retries a failed dispatch, because the offset has already moved past the line | read from the two rules together; against `skills/log-event-collector/SKILL.md:63` ("Advance the offset only to the last complete line") | medium | rewrite: keep a pending list, or move the offset only past accepted events |

### The workflow skills

| ID | Where | Text | What Opus 5.6 does with it | Source | Confidence | Action |
|---|---|---|---|---|---|---|
| W1 | `skills/execute-backlog/SKILL.md:159` | "refine first (point to `/backlog`)" | offers a way out that does not exist: `backlog` may not edit an issue that existed before | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/backlog/SKILL.md:86` ("never edit items that existed before this run") | high | flag: maintainer chooses: let `backlog` edit the one issue named, or refine by a comment |
| W2 | `skills/execute-backlog/SKILL.md:158` | "report and ask: proceed as-is" | asks about gaps, blockers and assignee in up to three separate stops of the same step | more cautious than needed (Prompting Claude Opus 5.6); the skill already joins questions for findings; against `skills/execute-backlog/references/execution-flow.md:155` ("ask everything pending in") | medium | rewrite: keep the three gates and ask them in one message |
| W3 | `skills/execute-backlog/SKILL.md:110` | "unlisted term always stops and asks" | stops on a term that the language rule lets the code keep with an inline reason | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/code-locale/SKILL.md:104` ("the code carries an inline waiver naming the reason") | high | flag: the stop was set on purpose; the maintainer decides which of the two texts holds |
| W4 | `skills/backlog/SKILL.md:267` | "offer to correct it" | offers the board correction in the middle of creating an item | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/backlog/SKILL.md:244` ("made after the item is created") | high | rewrite: show one line in the wizard and make the offer after the item exists |
| W5 | `skills/backlog/SKILL.md:303` | "ask instead of guessing" | stops before the preview over a field that can be changed later | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/backlog/references/backlog-config.md:192` ("warn and leave Status unset") | medium | rewrite: leave the field empty and name it in the preview |
| W6 | `skills/code-locale/SKILL.md:281` | "never" | says the hook only informs, so a denied write looks like a fault instead of the rule working | repository contradiction: the hook denies on PreToolUse; against `skills/code-locale/SKILL.md:261` ("The session hook denies a comment or docstring") | high | rewrite: describe both moments: deny before the write, inform after it (also line 312) |
| W7 | `skills/conventional-commit/SKILL.md:43` | "this catalog repo uses English" | told a false fact about this repository, whose subjects are in Portuguese | stale fact: `git log` of this repository | high | rewrite: keep only "check `git log` and match it" |
| W8 | `skills/conventional-commit/SKILL.md:125` | "Always use the `git commit -m" | "always" forbids the message file that command batches need | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/agent-delegation/SKILL.md:138` ("to a file, and the") | high | rewrite: allow `git commit -F <file>` |
| W9 | `skills/openspec-drivezone/SKILL.md:105` | "`openspec archive <id> --yes`" | archives before the pull request, since the closing group is swept there | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/execute-backlog/references/spec-rite.md:126` ("so the change stays **active** in that PR") | medium | rewrite: move the archive after the merge, in the skill and in the schema template |

### Reference code of the backend and game skills

| ID | Where | Text | What Opus 5.6 does with it | Source | Confidence | Action |
|---|---|---|---|---|---|---|
| R1 | `skills/assettoserver-plugin/SKILL.md:9` | "the runtime's forbidden constructs (command-module DI)" | routes on a ban the body withdrew | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/assettoserver-plugin/SKILL.md:159` ("the host itself supports both") | high | rewrite: say "house rules" in the description |
| R2 | `skills/assettoserver-plugin/SKILL.md:57` | "A fallback default here is a trap" | told to avoid a fallback and shown one as the example | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/assettoserver-plugin/SKILL.md:60` ("net9.0</TargetFramework>") | medium | flag: maintainer says which form the build should carry |
| R3 | `skills/assettoserver-ops/references/entry-list-skeleton.md:63` | "it enforces 2–4 mechanically" | skips the count by hand, trusting a check that accepts fewer clients than slots | repository contradiction; against `skills/assettoserver-ops/references/prelaunch-validation.md:16` ("≤ number of") | high | rewrite: name what the script does check |
| R4 | `skills/fivem-lua/references/events-registry.md:77` | "fails LOUDLY" | expects an error where the skill says there is none | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/fivem-lua/SKILL.md:130` ("silently never started") | high | rewrite: keep one of the two, after a check on a server |
| R5 | `skills/fivem-fallback/SKILL.md:152` | "20-attempt boot loop below" | looks for a loop that is no longer in the file | stale fact: nothing below matches | high | remove: drop the reference to the loop |
| R6 | `skills/fivem-nui-react/references/nui-bridge.md:81` | "cb({ ok = true })" | copies the example as written: answers success before the action runs | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/fivem-fallback/SKILL.md:94` ("must tell the UI when it fails") | medium | rewrite: name the reply as receipt only, or answer after the outcome |
| R7 | `skills/helm-migration/SKILL.md:272` | "Add to a `# Custom fields` section" | emits a field the chart ignores | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/helm-migration/SKILL.md:27` ("rather than emitting a field the chart will ignore") | high | rewrite: report the field as not found |
| R8 | `skills/helm-migration/SKILL.md:104-107` | "number: 3001" | copies the example as written: the single-port example has no `protocol` | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/helm-migration/SKILL.md:89` ("always explicit") | high | rewrite: add `protocol: TCP` |
| R9 | `skills/python-rest-api/SKILL.md:108` | "(`RecursionError`) \| 400" | writes a test that expects 400 and gets 422 with the handlers of the reference | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/python-rest-api/references/fastapi-envelope.md:147` ("and 422 when") | high | rewrite: state both codes and when each applies |
| R10 | `skills/python-rest-api/references/fastapi-envelope.md:99` | "body["data"] = exc.data" | copies the example as written: the error body carries `data`, a key its own schema does not have | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/python-rest-api/SKILL.md:66` ("details: Any \| None = None") | high | rewrite: use `details` in the handler |

### The three.js skills

| ID | Where | Text | What Opus 5.6 does with it | Source | Confidence | Action |
|---|---|---|---|---|---|---|
| G1 | `skills/r3f-animation/references/procedural-walk-cycle-bipedal-character.md:163` | "Math.sin(phase * Math.PI * 2)" | copies the example as written: one cycle takes 0.18 s instead of 1.14 s (six lines multiply by 2π twice) | arithmetic from the file; against `skills/r3f-animation/references/procedural-walk-cycle-bipedal-character.md:83` ("~1.14s per cycle") | high | rewrite: drop `* Math.PI * 2` on lines 148, 152, 159, 163, 168 and 175 |
| G2 | `skills/r3f-animation/references/procedural-walk-cycle-bipedal-character.md:57` | "50–75 (natural walk)" | two rows of one table disagree: 2 steps in 1.0 to 1.3 s are 92 to 120 steps a minute | arithmetic from the file; against `skills/r3f-animation/references/procedural-walk-cycle-bipedal-character.md:56` ("1.0–1.3s (2 steps)") | high | rewrite: correct the row |
| G3 | `skills/r3f-animation/references/procedural-walk-cycle-bipedal-character.md:151` | "const hipSway =" | copies the example as written: the sway is computed and the hips never move | read from the file; against `skills/r3f-animation/references/procedural-walk-cycle-bipedal-character.md:157` ("-hipSway *") | medium | rewrite: apply it to `bodyRef` |
| G4 | `skills/r3f-physics/references/colliders.md:152` | "rigidBody.current.addForce(" | copies the example as written: the force grows every frame | Rapier user guide: "Added forces are persistent across simulation steps" | high | rewrite: call `resetForces(true)` first, or apply an impulse scaled by `delta` |
| G5 | `skills/r3f-physics/SKILL.md:6` | "or character controllers" | loads the skill for a subject no file of it covers | stale fact: the words appear only in the description | high | flag: cover it, or drop it from the description |
| G6 | `skills/r3f-fundamentals/references/debugging-with-leva.md:177` | "state.clock.getDelta()" | copies the example as written: the clock was already read in the frame, so the number is not the frame rate | read from the example; react-three-fiber gives `delta` as the second argument | high | rewrite: use the `delta` argument |
| G7 | `skills/r3f-shaders/references/common-shader-patterns.md:107` | "normalize(normalMatrix * normal)" | copies the example as written: mixes a view-space normal with a world-space direction, so the rim moves with the camera | read from the example; against `skills/r3f-shaders/references/common-shader-patterns.md:119` ("cameraPosition - vWorldPosition") | high | rewrite: use one space for both |
| G8 | `skills/r3f-shaders/references/uniforms.md:119` | "clock, mouse, viewport" | copies the example as written: uses a deprecated field, and never reads it | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/r3f-fundamentals/references/jsx-elements.md:30` ("deprecated, use pointer") | high | rewrite: drop it |
| G9 | `skills/r3f-shaders/references/uniforms.md:124` | "resolution.set(viewport.width, viewport.height)" | copies the example as written: world units where the shader divides pixels | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/r3f-shaders/references/uniforms.md:38` ("gl_FragCoord.xy / resolution") | medium | rewrite: use `size` times the pixel ratio |
| G10 | `skills/r3f-geometry/references/custom-buffergeometry.md:191` | "merge geometry for best performance" | picks `<Merged>` to merge geometry; it creates instances | drei documentation: "This creates instances for existing meshes" | high | rewrite: describe it as instancing (also points-particle-systems.md:297) |
| G11 | `skills/r3f-interaction/references/selection-system.md:252` | "Prevent unnecessary raycasts" | adds `stopPropagation` to save raycasts; it stops delivery, after the ray was cast | react-three-fiber events page: it stops the event "from being delivered to farther objects" | medium | rewrite: say what it does |

### Documentation and the others

| ID | Where | Text | What Opus 5.6 does with it | Source | Confidence | Action |
|---|---|---|---|---|---|---|
| D1 | `skills/sprite-animation/references/cutting-sheets.md:108` | "within **2%** of the others" | passes a seated figure as tall as a standing one, the fault the skill tells about | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/sprite-animation/SKILL.md:84` ("182 px tall") | high | rewrite: limit the check to sheets of the same posture |
| D2 | `skills/documentation/references/information-architecture.md:176` | "**Tipo · Padrão · Faixa · Recarrega**" | writes Portuguese field names in the English tree; the shipped checker accepts only those | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/documentation/SKILL.md:386` ("written in English") | high | rewrite: accept both languages, in the text and in `check-doc-structure.py:72` |
| D3 | `skills/documentation/SKILL.md:329` | "and nothing else" | cannot obey both: the README list has no index, and a page over 100 lines must have one | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/documentation/SKILL.md:226` ("carries an index") | high | flag: maintainer chooses: add the index to the list, or exempt the README |
| D4 | `skills/documentation/SKILL.md:224` | "hold without exception" | adds an index to one-off records that owe none | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/documentation/references/information-architecture.md:63` ("owes no index") | high | rewrite: name the exception |
| D5 | `skills/documentation/references/templates.md:7-8` | "written in **bold** below is an *owned* shape" | finds no bold header row, so no table is recognized as owned | repository contradiction: no header row in the file is bold | high | rewrite: mark the owned tables another way |
| D6 | `skills/documentation/references/templates.md:28` | "Only the lead is mandatory" | may cut the quick start that the skill calls mandatory | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/documentation/references/information-architecture.md:357` ("Cutting a mandatory part of the closed list") | medium | rewrite: list the same mandatory parts |
| D7 | `skills/documentation/SKILL.md:292` | "Every document names an owner" | adds a footer that no template or example shows, or skips the rule | no template, example or checker carries it | medium | flag: maintainer chooses: show it in the templates, or drop it |
| D8 | `skills/documentation/references/examples.md:310-316` | "5. [Runbook](#5-runbook)" | copies an index whose sections are missing from the page | example over-indexing (prompt-audit 1c); against `skills/documentation/references/examples.md:316` ("## 2. Resources") | medium | rewrite: mark the omitted sections |
| D9 | `skills/svg-animation/references/technology.md:30` | "nine three.js skills" | repeats a wrong count; there are ten | stale fact: `ls -d skills/r3f-*` | high | rewrite: drop the number |
| D10 | `skills/claude-statusline/SKILL.md:190` | "It must collapse to **two** lines" | sees three lines and calls a working script broken | script run here: three lines with the skill's own input | high | rewrite: remove `cost` lines and `rate_limits` from the test input, and drop the `$0.00` warning |
| D11 | `skills/bug-hunter/references/track-python-pytest.md:20` | "remain the minimum case" | may settle for two requests, which the line above calls blind | two instructions disagree, and the model "often settles on the more cautious rule" (prompt-audit guide, Group 2); against `skills/bug-hunter/references/track-python-pytest.md:18` ("100+, not two") | high | remove: remove the sentence |

## Stops of execute-backlog

43 stops in `skills/execute-backlog/` (version 1.23.1), 40 of them deliberate. The three unneeded ones are extra questions,
not gates. Joining them removes no approval. Paths are relative to the skill.

| Where | Trigger | Class | Reason |
|---|---|---|---|
| `SKILL.md:82` | plan not approved yet (also :214 and execution-flow.md:36) | deliberate gate | nothing is edited before the person agrees |
| `SKILL.md:83` | merge (also :288, :304) | deliberate gate | outward and hard to undo |
| `SKILL.md:97` | a migration, a deploy or a destructive step | deliberate gate | cannot be undone |
| `SKILL.md:110` | a term outside the Glossary | deliberate gate | set on purpose (spec, glossary protocol); disagrees with `code-locale`, finding W3 |
| `SKILL.md:121` | a spec verdict looks unnecessary (also spec-rite.md:61) | deliberate gate | a silent downgrade is what the gate exists for |
| `SKILL.md:128` | the board refuses a card move (also board-sync.md:20) | deliberate gate | the card must walk every column |
| `SKILL.md:135` | issue not found | deliberate gate | there is nothing to run |
| `SKILL.md:137` | an open pull request already exists | deliberate gate | avoids duplicate work |
| `SKILL.md:153` | an issue with parts: which part to run (also split-sets.md:71) | deliberate gate | required by the spec |
| `SKILL.md:158` | goal, scope or criteria missing, or drifted | deliberate gate | never guess the scope |
| `SKILL.md:161` | an open or hidden blocker (also :162, board-sync.md:32) | deliberate gate | the work may be wasted |
| `SKILL.md:166` | assigned to another login | deliberate gate | somebody else holds the item |
| `SKILL.md:158-168` | the three rows above, asked one at a time | **unneeded stop** | join them in one message; the three gates stay (W2) |
| `SKILL.md:190` | a repository of the item has no local clone (also execution-flow.md:225) | deliberate gate | writes to the person's workspace |
| `SKILL.md:196` | several results, or size L or XL (also split-sets.md:182) | deliberate gate | required by the spec |
| `SKILL.md:254` | a criterion not met needs one of the six cases | deliberate gate | same six cases |
| `SKILL.md:254` | a gap that depends on something outside the run (also acceptance-tracking.md:85) | deliberate gate | the pull request would imply completeness |
| `SKILL.md:280` | unrelated findings, at the end | deliberate gate | no issue is created without an answer |
| `SKILL.md:281` | a finding set apart by the person | deliberate gate | an offer in the report; nothing waits for it |
| `SKILL.md:306` | a commit pushed after the yes | deliberate gate | the yes covers one head commit |
| `SKILL.md:323` | another pull request is based on this branch | deliberate gate | deleting the base closes it for good |
| `SKILL.md:326` | merge method not clear | deliberate gate | the merge is permanent |
| `SKILL.md:327` | a reading before the merge is not clean (also :329, :343) | deliberate gate | protects the default branch |
| `SKILL.md:331` | the person reviews | deliberate gate | the person chose it |
| `references/execution-flow.md:61` | no tier may run a slice | deliberate gate | inside the plan question, no extra stop |
| `references/execution-flow.md:64` | the work tree has changes that were there before | deliberate gate | they belong to the person |
| `references/execution-flow.md:86` | a slice still rejected at the ceiling tier | deliberate gate | stops endless retries |
| `references/execution-flow.md:141` | six cases: out of scope, public contract, other repository, dependency, no undo, twice the work | deliberate gate | each one changes what was approved |
| `references/execution-flow.md:151` | a goal that cannot hold, or another technology | deliberate gate | the approval no longer covers it |
| `references/split-sets.md:49` | an open blocker on the parent | deliberate gate | same question as the blocker of step 3 |
| `references/split-sets.md:47` | the set could not be read | deliberate gate | no facts to propose from |
| `references/split-sets.md:73` | every part waits or is under way | deliberate gate | nothing can start |
| `references/split-sets.md:75` | a closed part has open parts of its own | deliberate gate | the set is not finished |
| `references/split-sets.md:76` | the parent is already closed | deliberate gate | nothing to run |
| `references/split-sets.md:108` | a parent without criteria | deliberate gate | nothing can prove it; asked in the report |
| `references/split-sets.md:130` | another pull request would close the parent early | deliberate gate | closing is permanent in practice |
| `references/split-sets.md:137` | every part closed, parent open | deliberate gate | the skill never closes an issue |
| `references/acceptance-tracking.md:58` | a ticked box the run disproved | **unneeded stop** | put it in the one question of the gap gate, line 85 |
| `references/acceptance-tracking.md:106` | a criterion was rewritten during the run | **unneeded stop** | same: leave the box empty and use the gap gate |
| `references/validation-matrix.md:32` | a check that cannot pass inside the scope | deliberate gate | a red check is never shown as green |
| `references/validation-matrix.md:70` | a lower check level | deliberate gate | less proof than approved |
| `references/board-sync.md:53` | moving a card backwards | deliberate gate | undoes a state somebody set |
| `references/board-sync.md:100` | a board workflow pulls the card back twice | deliberate gate | stops the move, not the run |

Two things the text already does well for Opus 5.6, which can pause over a small side effect: a finding that belongs to
the item is solved without asking (`references/execution-flow.md:120`), and a failed assignment or an unreadable board does
not stop the run (`SKILL.md:219`, `references/board-sync.md:22`).

## What was looked at and left alone

- **Dispatch in `execute-backlog`** (`references/execution-flow.md:56-58`): a slice of a larger item always goes to an
  agent. The guide lists standing delegation orders as a pattern to test again on Opus 5.6. This one has a written reason
  and limits, so it stays. Low confidence, for the maintainer to weigh.
- **The gates that protect production**: the dry run and the scope and cluster checks of `k8s-tune-resources`, the proof
  and throwaway copy of `assettoserver-ops`, the secret scan of `assettoserver-plugin`, the board code of `backlog`. None is
  a finding.
- **Prices in `claude-statusline`**: they belong to issue #409.
- **Rejected for lack of proof**: `clampNum` letting NaN through (no input found that reaches it), the request id missing on
  a 500 of `python-rest-api` (not run), the old model name in the measurements of `lean-code` (dated on purpose), and
  capital letters or length by themselves.

## How it was done, and what it does not prove

**Assumptions.** The target is `claude-opus-5-6` inside Claude Code. The scope is `skills/`, `agents/` and
`claude/global/personal-rules.md`.

**Method.** The catalog was read against the prompt audit guide shipped with the `claude-api` skill, the Opus 5.6 prompting
and migration pages, and the effort page. Four readers on Opus 5.6 at `high` read 37 skills. The calling session read the rest,
the agents and the rules file, checked each reader finding at its line, and dropped those without a documented behavior or a
contradiction. Where a finding needed a run, it was run: the status line script, and the walk cycle arithmetic.

**Two departures from the guide.** It says not to use sub-agents for the classification: they only read, and the
classification was made in one place. It says to skip history in a linked work tree: `git log` was used only to see which of
two texts is newer.

**What the sessions loaded.** The probe passed on both clients before the first reply. The tools were exactly Glob, Grep and
Read. There was no shell and no write tool, no MCP server, no hook and no plugin of the maintainer. A session could not reach GitHub,
send a notification or change a file. The first three probes failed for a reason explained in the protocol.

**Money.** US$ 4.26 in 98 sessions, as reported by Claude Code, failed probes included. The limit was US$ 5, and the runner stops
at US$ 4.50. The readers ran inside the calling session and are not in this amount.

| Stage | Sessions | US$ |
|---|---|---|
| Probes | 11 | 0.42 |
| Tier aliases | 6 | 0.02 |
| Replies, `terse` | 18 | 1.04 |
| Replies, `plain` | 18 | 0.90 |
| Replies, `rewrite` | 12 | 0.62 |
| Blind reader | 30 | 1.05 |
| Effort task | 3 | 0.21 |

**Limits.**

- This audit did not run the skills. It has not measured what any change does on a project. Test each change before you rely on it.
- `.env` files, credential files, private keys, and a coding agent's settings and MCP files are outside this audit, so a
  prompt or model ID kept in one may not have been checked.
- The deciding pairs ran on a client older than the supported one. The six pairs on 2.1.354 are the check.
- The three.js and game examples were not executed here.
