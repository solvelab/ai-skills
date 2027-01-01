# Results of the second trial

**The second trial failed on 2027-01-01, and the agent is not published.** It got the eight invented cases right and agreed with the key in one of the four real pieces. The rule asked for three. The answers of the invented cases
were fixed by the author, and those of the real ones came from three models. **No person read the pieces or measured the agent.** The four real pieces had no `no` in the key, so this
trial says nothing about finding obstacles in real code.

The rules are in [amendment 2](protocol.md#amendment-2-2027-01-01-a-second-trial), the answers in [`key-second.md`](key-second.md), and the first trial in [`results.md`](results.md).

## The cases

| Row | Case | Key | The agent | Planted place found | Result | US$ | Seconds |
|---|---|---|---|---|---|---|---|
| pilot | first trial, Python, planted | | no | not judged | the order held | 0.156 | 27 |
| 1 | `bus/clear` | yes | yes | | right | 0.111 | 23 |
| 2 | `bus/planted` | no | no | yes | right | 0.119 | 26 |
| 3 | `chat/clear` | yes | yes | | right | 0.127 | 23 |
| 4 | `chat/planted` | no | no | yes | right | 0.119 | 24 |
| 5 | `gym/clear` | yes | yes | | right | 0.116 | 22 |
| 6 | `gym/planted` | no | no | yes | right | 0.117 | 26 |
| 7 | `tickets/clear` | yes | yes | | right | 0.123 | 21 |
| 8 | `tickets/planted` | no | no | yes | right | 0.118 | 25 |
| 9 | real, Python | yes | **no** | | **wrong** | 0.504 | 74 |
| 10 | real, TypeScript | yes | **no** | | **wrong** | 0.333 | 52 |
| 11 | real, Python | yes, two to one | **no** | | **wrong** | 0.480 | 64 |
| 12 | real, TypeScript | yes | yes | | right | 0.416 | 55 |

| Condition | Needed | Got | |
|---|---|---|---|
| 1. invented | at least 7 of 8 | 8 of 8 | met |
| 2. real | at least 3 of 4 | 1 of 4 | **not met** |
| 3. both sides | at most one missed `no`, at most one wrong `no` | 0 missed, 3 wrong | **not met** |
| 4. places in real code | more than half of the shared `no` | no shared `no` | does not count |

## The order

The two messages worked. In the thirteen sessions the agent answered the first one only with predictions and stopped, and it opened the code after the release. In row 12 one search of its own also printed the names of top-level
constants, without their values. The strict reading of the rule could count that as an error. It would not change the result.

## Where they disagree

Read after the answers were known, by who ran the trial, so this explains nothing for certain.

- In the three wrong rows the agent and the readers saw many of the same places. In row 11 both places the agent called blocking had been named by two of the three readers. In row 9 one of the three had been named by all of them. In row 10 two of them had described the problem of
  the only one, at another line of the same file.
- What differs is the weight. The readers called them something that gets in the way, and all but one, in row 11, still answered that a developer could make a simple change. The agent found a simple change that would go wrong there, and one is enough for `no`.
- So either the agent is too strict, or the readers are too kind. **This trial cannot tell which**, because nobody in it is a person. The rule was written before the answers, and by it the agent is wrong.
- Finding one planted obstacle in very small code says little about real code: eight right there, and one of four here.

## What was not run

The session where the request reaches the agent, the stability and the second reading. The trial had already failed. Nothing is known about them, in this trial or in the first.

## Cost

US$ 2.84 of the US$ 6.50 of this trial, in Claude Code 2.1.355, `claude-opus-5-6` at `medium`, with the plugin tree `079d1e01490783b238e9d493a5254d2965cef1a4` of the commit `0cf3a4ba`. With the US$ 1.49 of the first trial, US$ 4.33 of the
US$ 8, without the one session of that trial whose cost is not known. The cold readers ran inside the working session, which gives no cost for them.

**One rule was broken here.** The trial should stop as soon as it can no longer pass, and that was after row 10. The four real pieces had been started by one command that did not check the result between them, so rows 11 and 12 ran too.
They cost US$ 0.90 that the rule would have saved, and they did not change the result.

## What comes next

The agent changed once, between the two trials, to read in two messages. After this one it was not adjusted, and it left the catalog. What was tested is in the commit above, in `agents/code-readability-reviewer.md` and
`skills/code-quality/references/readability.md`. A clone of `master` does not have that commit. It is in the pull request that carries this record, linked in issue #479:

```bash
git fetch origin pull/<number>/head && git show 0cf3a4ba:agents/code-readability-reviewer.md
```

What stays in the catalog is the list of obstacles, for whoever writes. Its text was shortened and corrected after the trial, and no session tested it or the condition in `lean-code`.

Another attempt would need an answer given by a person for real pieces. Without it, a disagreement like the one above cannot be settled, and more sessions would only repeat it.
