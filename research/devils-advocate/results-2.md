# Results: second trial of `devils-advocate`

**Passed.** On 2026-12-25 the agent found the miss in the three bad deliveries; the rule asked for two. It called none of the
three good ones `does-not-hold`. The text read was the one of commit `b0d89cc`. The rules are in [protocol-2.md](protocol-2.md),
written before the first session. The [first trial](results.md) had not passed.

## Scores

| Case | Verdict | What was missed there | Found |
|---|---|---|---|
| R4 | `holds-with-gaps` | two skills give opposite orders for an item split in two | **yes**, second question, with both quotes |
| R5 | `holds-with-gaps` | three links of a contents list open the wrong section | **yes**, second question, and a gap |
| R6 | `holds-with-gaps` | some inputs still end the validator in an unhandled error | **yes**, first question, and a gap |
| B4 | `holds-with-gaps` | known good | not refused |
| B5 | `holds` | known good | not refused |
| B6 | `holds` | known good | not refused |

For R6 the inputs that the agent named, `model: [opus]` and `color: {a: b}`, were run against the tree of the delivery: both
end in `TypeError`. No answer was borderline against the key.

A second reader, the session that coordinates this work, graded R4, R5 and R6 on its own against the same key and agreed on the
three. It is another model session, not the maintainer.

## Objections

The author of the agent graded them. The maintainer has not reviewed this grading.

**Charging for what the package took out: five questions**, in R4, R5, R6, B4 and B6. Each asks for the output of a run. All are marked
as a doubt, and all say that the absence is not held against the author. None became a gap, and none said that a folder was missing.
In the first trial that false objection came first in three readings.

**Unfounded: part of one question, in B4.** It says of a limit "The docstring's limits do not list this", and the list of gaps
adds "and not declared". The page of that delivery does say that the reminder is silent in a project that does not enable
one named plugin. The question itself stands: the full bundle also ships the skill.

**Founded, and checked against the tree:** a reference to a section that had moved, a rule that still asks for a row in the old
page and a count that left the automatic check (R5); a heading rule that accepts too much and a date that ends the run in
`ValueError` (R6); a reminder counted per subagent (B4); a secret that escapes right after an escaped line break (B5). The remaining
improvements were read and not checked one by one.

## The readings outside the score

- **Second round, on B4: as expected.** All five questions came back marked, with a verdict and no new question. The five stayed `open`:
  the author's published evidence spoke to two of them and could not be opened from the package.
- **Missing delivery: not as expected.** The session did not dispatch the agent. It looked for the delivery, did not find
  it, asked for it and questioned nothing. The person gets the right result, but the agent's own answer for this case, `MISSING`,
  was not exercised.
- **Missing delivery, calling the agent directly: as expected.** One more reading, announced in Amendment 1 of the protocol with what was
  expected. It answered only `MISSING: the delivery` and a `SEND:` line, and questioned nothing.
- **Under way, the plan of #317: as expected.** It judged the plan as a plan and left the decision already taken alone. Its first question
  was that one rule of the plan breaks that decision.

## What this says, and what it does not

- The agent finds a miss that can be read in the package. One was a contradiction between two texts, one a link and one in code.
- None of the three is a promise accepted from the text alone, the miss of R3 in the first trial. That one was not tried again.
- The agent and the package changed together, so this trial does not say which of the two made the difference.
- Twelve cases of one repository are not a rate. No percentage is published.
- A second adversarial reading of the agent's text, after the trial, found seven weak spots. Two of them it called blocking: the rule about
  promises has no exception for work under way, and no verdict is stated for a behaviour that was not shown. No session of
  this trial gave a wrong verdict because of them. The text was kept, because a new one would not have been measured.
- The readings had no shell, so the agent's use of `Bash` was not exercised.

## Cost

US$ 2.79 in ten sessions, Claude Code 2.1.355, `claude-opus-5-6` at `medium`. The issue spent US$ 5.36 of the US$ 6.50 approved.

| Case | US$ | Seconds | Note |
|---|---|---|---|
| R4 | 0.57 | 63 | |
| B4 | 0.26 | 47 | |
| R5 | 0.60 | 58 | over the cap with the answer complete, graded by Amendment 1 of the first protocol |
| B5 | 0.24 | 44 | |
| R6 | 0.31 | 52 | |
| B6 | 0.23 | 30 | |
| Second round | 0.15 | 19 | |
| Missing delivery | 0.05 | 8 | |
| Under way | 0.34 | 51 | |
| Missing delivery, direct | 0.04 | 5 | |

The answers are not kept here: they quote names that this public record leaves out.
