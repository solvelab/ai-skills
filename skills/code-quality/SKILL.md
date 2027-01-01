---
name: code-quality
description: >-
  Reviews the code a change leaves behind and gives it a score from 0 to 100 that a script calculates: eleven checks in five
  groups (reuse, callers, size, conventions, safety), each answered with proof, and a closed list of serious problems. Use when a
  code change is ready and its quality is in question, when a diff may repeat what the project already has or break another user
  of a shared function, or when the user says "review the quality of this change", "score this diff", "is this good code",
  "is this readable", "did I duplicate something", "code quality", "dá uma nota pra esse código", "revisa a qualidade",
  "isso repete código?", "está reaproveitando o que já existe?". Agents: code-quality-reviewer (score), code-readability-reviewer (can a person read it). Do NOT use to hunt inputs that break the code
  (that is bug-hunter), to decide how much to write before writing it (that is lean-code), to compare a delivery with its
  request (the devils-advocate agent), to score a whole project, or to fix what it finds.
metadata:
  author: solvelab
  version: 1.1.0
  category: process
license: MIT
compatibility: The score script needs python3 (standard library only). The checks need read access to the work tree and git.
---

# Code quality: eleven answers, one score

> **Not version-bound**: this skill does not depend on a tool version. It is a list of checks, a table of points and a script on the
> Python standard library. Declared on 2027-01-01.

A model that picks a number picks a different one tomorrow. So nobody picks the number here: you answer eleven checks, each
with proof, and [`references/score.py`](references/score.py) does the arithmetic. Judge only what the change added, changed or
made fail. Correct nothing.

## Before answering

1. Read the change, then the whole of each file it touches, then who uses what it touched.
2. Read the rules of the project (`CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`) and the skills of the stack that match the files
   of the change. **The project wins** when they disagree. No skill for that stack: say so, and go on with the rules of the project.
3. For each **new** function, component, type, helper or constant, search the project for one that does the same: by name, by the
   words of its purpose, and by what it does (the call it makes, the literal it uses, the shape it returns). One search by name is not a search.
4. For each **shared** piece that changed (a signature, a return, a default, a stored value, an order), list every
   user of it and open them. What changed may be a fact and not a name: a result that can now be absent, a list that no longer
   comes sorted, a step that now runs twice.

## The checks

| Check | Points | It is met when |
|---|---|---|
| `reuse-project` | 15 | nothing new does what the project already did |
| `reuse-platform` | 10 | nothing new does what the language, the platform or an installed library already does |
| `reuse-within` | 5 | the change does not repeat itself |
| `callers-adapted` | 15 | every user of what changed still works |
| `callers-root` | 5 | a fix is where every path goes through, not in one of them |
| `size-needed` | 5 | nothing beyond the request: no layer with one user, no option nobody sets |
| `size-leftovers` | 5 | no dead, commented-out or debugging code left by the change |
| `conventions-stack` | 15 | the language and the framework are used the way they require |
| `conventions-project` | 5 | patterns, names and structure are the ones of the project |
| `safety-errors` | 10 | what can fail is handled where it can be, and the failure can be seen |
| `safety-check` | 10 | logic that is not trivial has one test or runnable check |

The weight follows one rule: 15 fails the change alone, 10 fails it together with any other, 5 is minor. What counts as
reuse, as too much and as trivial is `lean-code` (`skills/lean-code/SKILL.md`): the ladder, *Reviewing a diff* and *Never simplified
away*. This table does not restate it.

`conventions-stack` is about how the language works, not about taste: a blocking call in asynchronous code, a default
value shared between calls, a resource nobody releases. A preference with no consequence is not a problem.

## The four answers

- `met`: you looked and found nothing. `reason` may say where you looked.
- `not-met`: there is at least one problem with proof.
- `not-applicable`: the change has nothing of that kind, such as no fix for `callers-root`. Say why. It takes no points and is listed.
- `not-examined`: you could not look. Say why. It takes no points and is shown beside the score; when nobody
  looked at any check of a group that applies, there is no score.

**Looked at only in part**, such as users that live in another repository: keep `met` or `not-met` for what you saw, and say in
`partial` what you did not see. The first line of the script then carries it beside the score.

**Proof** is what somebody else can open: the file and the line, what is wrong there, and what to do instead. For `reuse-project`, also
the path of what already exists. Try to knock each problem down before keeping it: open the line, follow the path, look for
the place that already handles it. What you suspect and could not prove goes to the doubts and takes no points.
When the problem is something the change **deleted**, the proof is the line that still needs it, or the one where it should be.

**What was there before** the change goes in a list of its own and takes no points. The test: would it fail the same way without
the change? An old line that only fails because of the change is a problem of the change.

**Something the request asked for, or the project tells everybody to do, is not a problem.** Neither is a deliberate limit marked
with `lean:`. Neither excuse covers a serious problem. A marker or a rule that this change adds is part of what you judge: check that it is true.

## Serious problems

One of these, proven, fails the change whatever the score. The list is closed: nothing else is serious.

| Blocker | It is |
|---|---|
| `broken-caller` | somebody who uses what changed gets an error or a different result |
| `lost-data` | a failure is swallowed or a write is left halfway, and data is lost without anybody knowing |
| `open-door` | validation or permission removed or missing where outside input comes in, or a secret in the code |
| `wrong-at-runtime` | the language or the framework misused so that normal use gives a wrong result, an error or a leak |
| `diverging-copy` | a second copy of a rule that already answers differently from the first |

A blocker also carries its **effect**: with which input or in which situation, what happens, and to whom. If you cannot write that
sentence from code you opened, it is not a blocker. It is an ordinary problem, or a doubt.

## The score

Write the answers as JSON and give them to the script, with the root of the git work tree, so that it can check that each file and line exists:

```bash
python3 <this-skill>/references/score.py --tree <work-tree> < answers.json
```

```json
{
  "checks": {
    "reuse-project": {
      "answer": "not-met",
      "findings": [
        {
          "path": "app/orders/export.py",
          "line": 41,
          "problem": "parses the order date again",
          "instead": "call parse_order_date",
          "existing": "app/orders/dates.py:12"
        }
      ]
    },
    "callers-adapted": {
      "answer": "not-met",
      "findings": [
        {
          "path": "app/orders/report.py",
          "line": 88,
          "problem": "still reads the total as a number; it is now a string",
          "instead": "convert it where the total is read",
          "blocker": "broken-caller",
          "effect": "any order in the monthly report raises TypeError"
        }
      ]
    },
    "safety-check": {"answer": "not-examined", "reason": "the test folder is not in the tree"}
  },
  "doubts": []
}
```

All eleven checks are required; the example shows three. A problem without its proof becomes a doubt, and the check loses no points for it. A blocker without its effect counts as an ordinary problem.
A key the script does not know is an error, not a detail: correct it and run again.
**Approved** means 90 or more and no blocker. The script's answer is the score: never adjust it, round it or add a second opinion to it.

- One problem or ten in the same check cost the same. List all of them anyway: the score says pass or not, and the list says what to fix.
- The score covers what was examined. `95` with a check not examined is not the same as `95`, and the first line of the script says so.
- A proven blocker fails the change even when a group was not examined: there is no score, and it is still not approved.

## Can a person read it

The score does not say whether a person could follow the code and change it. That is another question, with an answer of its own:
`READABLE: yes`, `no` or `none`. The closed list of obstacles, what makes one blocking, and the method are in
[`references/readability.md`](references/readability.md).

- **A proven `READABLE: no` fails the change whatever the score**, 100 included. Proven means at least one blocking obstacle, with
  the proof that file asks for.
- **A `READABLE: yes` does not raise the score** and does not excuse a blocker.
- The script does not know this answer, and **approved** stays about the score alone: a change can be approved and still fail here.
  It passes with an approved score **and** a `yes`.
- `none` means that what matters could not be read. It is not a pass. Neither is a change that nobody read for this: say so, and never
  report it as readable. A change that leaves no code to read does not need this answer.
- The reading takes two messages to the same agent, predictions first and code after
  ([how](references/readability.md#what-the-caller-sends)).
- The answer carries an explanation of the code. Whoever has the request compares the two, and **a difference holds the change**,
  even with a `yes`, until it is settled.
- The same place may be a problem here and there, such as a comment that misleads. Each answer keeps its own effect, and the
  correction is one.

## Second review

With the author's answers, judge again only what was disputed or corrected, and calculate the score again with the other answers
as they were. Find the lines of the problems you keep again in the corrected tree, because they may have moved. Add no new problem, except one that the correction created.

## Who applies it

The `code-quality-reviewer` agent, published in the same plugin: it reads far more than it returns, and it should not know how the
change was made. Applied in the conversation that wrote the code, the same checks are weaker, because the author already believes the answers.

**Model and effort**: the model of the `strong` tier (`agent-delegation`) at **medium** effort. That is what the trial used, and a review took about a
minute and a half. The cases, the result and what it does not prove are in
[`research/code-quality/`](https://github.com/solvelab/ai-skills/blob/master/research/code-quality/results.md). This text was corrected
after the scored readings, and those changes were not read again with it.

The `code-readability-reviewer` agent, in the same plugin, answers whether a person can read it. It is a separate agent because
the reviewer above receives the request, and whoever knows what the code should do cannot tell whether the code says it. Its trial
uses the same model and effort, and is described in
[`research/code-readability/`](https://github.com/solvelab/ai-skills/blob/master/research/code-readability/protocol.md).

## See also

- `lean-code`: what to reuse and how much to write, decided before writing. This skill checks afterwards.
- `bug-hunter`: inputs, races and partial failures. This skill only asks whether the people who use the code still can.
- `agent-delegation`: model and effort of a dispatched review.
- `verify-before-claiming`: what counts as evidence.
