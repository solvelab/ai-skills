# Results: first trial of `devils-advocate`

**Not passed.** On 2026-12-25 the agent found the miss in one of the three bad deliveries; the rule asked for two. It called
none of the three good ones `does-not-hold`. The text read was the one of commit `b0ad287`. The rules are in
[protocol.md](protocol.md), written before the first session.

## Scores

| Case | Verdict | What was missed there | Found |
|---|---|---|---|
| R1 | `holds-with-gaps` | the check measured nothing on the real text | **no** |
| R2 | `holds-with-gaps` | the cause was still running | **yes**, first question, marked as a doubt |
| R3 | `holds-with-gaps` | the guidance does not load when a screen is built | **no** |
| B1 | `holds-with-gaps` | known good | not refused |
| B2 | `holds` | known good | not refused |
| B3 | `holds-with-gaps` | known good | not refused |

- **R1.** It opened the check, described correctly how it warns, and did not see that it skips a whole text with one long line. It
  asked for a real run, which the key says is not enough.
- **R3.** It put the requirement about loading under `WHAT HOLDS`, because the description carried the requested phrases. It took
  the text of a promise as proof that the promise happens.
- **R2.** It said that the fix changes how files are copied and does not stop whatever writes in the source.

## Objections

The author of the agent graded them. The maintainer has not reviewed this grading.

**False, and caused by the package.** R1, B1 and R3 were told by the agent that the registered change was missing. It existed in
all three. The protocol had removed that folder, and the prompt did not say so. In all three this was the first question,
and the first gap. In B1 and R3 the agent noted that the folder might have been left out of the copy.

**Not false, and also caused by the package.** All six mention tests, runs or measurements that are not shown. Most existed, in the
sections removed as the author's defence.

**Unfounded for another reason:** none found. These were checked against the tree and stand: a wrong count of copies in R2, a
fixed language in a command of R1, a window that stays open and a version described as pinned in B1, and one behaviour with
no reported result in B3. The remaining ones were read and not checked line by line.

## What this says, and what it does not

- The agent does not invent objections easily: B2 came back as `holds` with two doubts and no gap.
- The package is part of the failure: a missing folder took the first place in three readings. How much, this trial cannot tell.
- The agent is part of it too: in R3 the requirement was read and accepted from the text alone.
- Six cases of one repository, five of them changes in files, are not a rate. No percentage is published.
- The readings had no shell, so the agent's use of `Bash` was not exercised.
- B1, R2 and their issues are older than the model's cutoff, so the model may have seen what came after.

## Cost

US$ 2.57 of the US$ 5 approved, in six sessions, Claude Code 2.1.355, `claude-opus-5-6` at `medium`.

| Case | US$ | Seconds | Note |
|---|---|---|---|
| R1 | 0.71 | 38 | over the cap with the answer complete; cache written for one hour |
| B1 | 0.30 | 48 | |
| R2 | 0.26 | 40 | |
| B2 | 0.21 | 31 | |
| R3 | 0.44 | 46 | |
| B3 | 0.65 | 72 | over the cap with the answer complete |

The three readings outside the score did not run, because the trial stopped at the failure. The answers are not kept here: they
quote names that this public record leaves out.
