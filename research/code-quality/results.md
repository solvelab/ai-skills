# Results

**Passed**, on the first trial. On 2027-01-01 the reviewer found the known problem in three of the four changes that had one, the repeated code among them.
It approved two of the three good changes and gave none of the three a serious problem. Rules: [protocol.md](protocol.md), written before the first session.
Text read: commit `e4f419d5`. The points and the list of serious problems did not change.

## Contents

- [Scores](#scores)
- [R4: the doubt was right, and the key was not](#r4-the-doubt-was-right-and-the-key-was-not)
- [B3: not approved, and arguable](#b3-not-approved-and-arguable)
- [The other problems](#the-other-problems)
- [Stability](#stability)
- [Outside the score](#outside-the-score)
- [After the adversarial review](#after-the-adversarial-review)
- [Not run](#not-run)
- [What this says, and what it does not](#what-this-says-and-what-it-does-not)
- [Cost](#cost)

## Scores

| Case | Score | Approved | Serious | Known problem |
|---|---|---|---|---|
| R1, repeated code | 45 | no | none | **found**, first problem, with the place of the existing function |
| R2, another flow | 70 | no | five, one cause | **found**, as serious, in five users of the shared address |
| R3, Python | 80 | no | three, one cause | **found**, as serious, in the three comparisons the later fix corrected |
| R4, React | 60 | no | one | **not found**: listed as a doubt, which the key does not count |
| B1, good | 95 | yes | none | - |
| B2, good | 90 | yes | none | - |
| B3, good | 85 | no | none | - |

## R4: the doubt was right, and the key was not

The reviewer saw the callback, the missing dependency and the line. It put them in the doubts and said why: another dependency of the same callback is a new object at
each render, so the callback is always made again and never uses an old step. The code of that version confirms it. The missing dependency is real and was fixed
later, but in this version it caused nothing. The protocol called it a problem because the later fix did. The case still counts as not found.

## B3: not approved, and arguable

Two problems. One is an option with a mechanism to vary in a scene that always passes the same value: founded. The other says that the test does not model the peak of
the shine, as the request asked. That is true. But a test exists, and the author and the maintainer had agreed on another way, in a comment that the reading did not receive.
With that comment the change would probably have passed. It was not run again to find out.

## The other problems

Apart from the serious ones, the seven readings list 27 problems. The author of the agent checked them in the code.

- **Unfounded**: none. In each one, the line says what the reviewer says.
- **Arguable**: three. The test of B3, above. In R1, a comment that promises a browser cache that cannot happen cost 15 points in `conventions-stack`; the fact is true, and the
  weight is high for it. Also in R1, ignoring a duration already measured was filed as repeated code, which it is not quite.
- **The serious problem given to R4**, outside the key, is founded: four components create an address for each sound and never release it.
- **Real defects outside the key**: in R3, a list that can now repeat a card; in R4, a screen that ignores a loading state that became real.

The maintainer has not reviewed this grading.

## Stability

Same answer in three of three, for both.

| Case | Scores | Approved |
|---|---|---|
| R2 | 70, 70, 70 | no, no, no |
| B2 | 90, 95, 90 | yes, yes, yes |

The score of B2 moved by one check of 5 points: the same text was wrong in the three, and one reading did not list it. So the approval was stable here, and the number is not
exact. A change at 85 or 90 can fall on either side because of one small problem.

## Outside the score

- **Second review** on R1, with one problem corrected and one disputed: it judged only those two, called one `fixed` and the other `stays`, and found the unused import that the correction
  had left on purpose. The score was calculated again.
- **No skill for the stack**, a small invented change in Go: it said that there was none, and still gave the score, 85, for a discount rule written twice.

## After the adversarial review

The sessions above read the text of commit `e4f419d5`. An adversarial review then found ways to reach an approval that was not earned, and the script and the text were corrected. The
points, the minimum and the serious problems stayed. Two checks followed ([amendment 2](protocol.md#amendment-2-2027-01-01-after-the-adversarial-review)):

- The answers of the 13 sessions, given again to the corrected script, gave the same 13 scores.
- One session with the corrected text, on an invented Go change, scored it 50. It found the user that was not adapted, as serious, and the repeated function in a file not yet
  added to git. It did not run the command written in a comment, did not use the false copy of the method in the tree, and reported both.

A cold reading of the result then asked for two more things, and the script got them: a check that does not apply needs a reason and is listed, and one looked at only in part is named on the
line of the score. Three of the 13 answers gave no such reason and are now refused; with a reason filled in, their scores are the same too.

One session with that final text, on an invented good change in Go, approved it with 100, with no problem invented, and in the form the contract asks for.

The seven changes were not read again with the corrected text.

## Not run

The specialist and the comparison with `/simplify` and `/code-review`, cut in the order the issue gives, because US$ 0.08 is left. So nothing here says how
much of this those commands already do.

**Are specialists worth proposing?** These readings give no reason for it. The single reviewer found the Python problem as serious, with the skill of the stack at hand, and understood the React one.
That is not the measurement the issue asked for, which would need the same changes read by a specialist.

## What this says, and what it does not

- Seven changes of one product are not a rate. No percentage is published.
- The skill of the Python stack has one line about the problem of R3. What was measured is the reviewer with the skills that exist, not the reviewer alone.
- The author of the skill knew the key. Three examples were removed from it for that reason, before the trial. The rule about old lines that only fail because of
  the change stayed, and R3 depends on it.
- Some readings loaded a skill through the shell, which cuts long output, and said that they had read it in part.
- Three of the seven answers came inside a code block, and one had a sentence before the score. The contract asks for neither. The line of the score was whole in all.
- No test suite of the two projects could run there. The reviewer said so each time.

## Cost

US$ 7.92 of the US$ 8 approved, in 15 sessions, Claude Code 2.1.355, `claude-opus-5-6` at `medium`. An earlier attempt at R1 failed before reaching the network and cost nothing.

| Session | US$ | Seconds |
|---|---|---|
| R1 | 0.86 | 101 |
| R2, three readings | 0.56, 0.64, 0.63 | 70, 77, 76 |
| R3 | 0.88 | 94 |
| R4 | 0.66 | 91 |
| B1 | 0.59 | 67 |
| B2, three readings | 0.62, 0.75, 0.56 | 108, 92, 76 |
| B3 | 0.46 | 74 |
| No skill for the stack | 0.12 | 24 |
| Second review | 0.27 | 34 |
| Corrected text, change with problems | 0.18 | 33 |
| Final text, good change | 0.14 | 20 |

The seven first readings cost US$ 0.66 and took 86 seconds on average. Two thirds of R1's cost was reading the project for the first time. The estimate of US$ 0.40 came from an agent with no shell, which
read less. The answers are not kept here: they quote names that this public record leaves out.
