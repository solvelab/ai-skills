# Results

**The trial failed on 2027-01-01, and was stopped after three of the eight readings.** The agent is not published. The key came from three models, and no person read the pieces or measured the agent
([amendment 1](protocol.md#amendment-1-2027-01-01-the-key-comes-from-models)).

## Why it failed

The agent has to write what it expects from the names before it opens the code. In the three readings it never did: it read the method, searched the definitions, and opened the code in the next command. No text came
between the two. Its answers then listed predictions (4, 14 and 4) that nobody can check.

By [Predictions first](protocol.md#predictions-first), such a reading is an error of the agent, whatever it answered. On a piece with `yes` in the [key](key.md), an error counts as a wrong `no`. The three were on rows with
`yes`, and only one is allowed. From the second reading on, no result of the others could change that, so the run was stopped to save the money. The third was already running and was left to finish.

| Row | Key | The agent's word | Predictions before the code | Counts as |
|---|---|---|---|---|
| 1 | yes | no | none written | error |
| 2 | yes | yes | none written | error |
| 3 | yes | yes | none written | error |
| 4 to 8 | | not read | | |

Without the rule of the predictions, two of the three words would agree with the key. Three readings are too few to say more, and none of them was on a row with `no`. In row 1, the place the agent called blocking is one that two of the
three cold readers also named, as something that only gets in the way.

## What was not run

Five of the eight readings, the invented pairs, the session where the request reaches the agent, the stability and the second reading. Nothing is known about them: not whether the agent finds a planted obstacle, nor
whether the request changes its answer.

## Cost

US$ 1.49 of the US$ 8, in Claude Code 2.1.355, `claude-opus-5-6` at `medium`. The cold readers ran inside the working session, which gives no cost for them, and are not in this total.

| Session | US$ | Seconds |
|---|---|---|
| row 1, first attempt: the isolation hid the address of the name server, and nothing reached the network | 0.00 | 188 |
| row 1 | 0.53 | 66 |
| row 2 | 0.54 | 59 |
| row 3 | 0.42 | 53 |

The session of row 4 was stopped as it started, and left no record of its own. Its cost, if any, is not known.

## What comes next

The text of the agent was not changed. A new trial needs other pieces and a new approval of the cost, by the [pass rule](protocol.md#pass). An instruction to write before opening the code was not enough. Asking for the
predictions in one message, and sending the order to open the code only in the next, would make the order certain. This was not tested.
