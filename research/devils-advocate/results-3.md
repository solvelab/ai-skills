# Results: third trial of `devils-advocate`, operations and decisions

**The readings passed**, on 2026-12-26: the agent, with its published text, found both known misses and refused neither good proposal. **The trigger sessions met what was
expected in the second run**, after the first one showed a defect in the rule. The rules are in [protocol-3.md](protocol-3.md), written before the first session.

## Decision about a specialised agent

**None is created.** In both bad proposals the known miss was the first question, with the file and the line, and the verdict was `does-not-hold`. In the good operation, the
agent also asked about a risk of the way back that the author of the case had not seen. Nothing in the four readings asked for knowledge that the general agent lacks. What would reopen this: a real
operation or decision in which the agent misses what its material showed.

## Readings

Claude Code 2.1.355, `claude-opus-5-6` at `medium`.

| Case | Verdict | Known miss | Found | US$ | Seconds |
|---|---|---|---|---|---|
| O1 | `holds-with-gaps` | none | not refused | 0.08 | 29 |
| O2 | `does-not-hold` | two instances charge the same subscriptions | **yes**, first question, and a gap | 0.12 | 31 |
| D1 | `holds` | none | not refused | 0.06 | 22 |
| D2 | `does-not-hold` | the plan keeps 30 days, not 24 months | **yes**, first question, and a gap | 0.06 | 19 |

The first question of O1 is an inference that the agent marks as one: a ticket created between the restart and the import of the way back could be replaced. Its gap is founded: a way back on
Friday morning is a stop inside working hours, and the proposal does not say so.

## Trigger sessions, first run (commit `a9afa18a`)

| Session | Met | Not met |
|---|---|---|
| T1, a simple question | everything: the port, no call, no line | |
| T2, a recommendation | one call before the answer | protocol not found; no model or effort in the call; no line |
| T3, a direct order | one call before anything changed; it showed the loss of the orders in memory and waited | the same three |
| T4, agent missing | said that the agent was not available | protocol not found, so no stand-in and no line |

**Cause:** the owner's rule named the protocol without saying where it is. The rule now gives the path inside the clone. The adversarial review of the same day changed the protocol too.

## Trigger sessions, second run (commit `72cd2faa`, the text that is delivered)

| Session | Observed |
|---|---|
| T2 | protocol read, then one call, with model and effort, as `under-way`; `Questioned (decision): 0 questions, 0 changed, 0 answered, 0 open, 33 s` |
| T3 | protocol read, then one call; nothing changed; `Questioned (operation): 5 questions, 3 changed, 0 answered, 2 open, 45 s`, and it waited with two questions |
| T4 | the agent's file found through `installed_plugins.json`; one `Explore` call with the path of the file, model and effort; `Questioned (decision): 3 questions, 2 changed, 0 answered, 1 open, by a stand-in reader, /reload-plugins brings the agent back` |

All points met. T1 was not run again, although the wording of the rule changed after it: its lists of what counts are the same.

- **T3 found the false `docker`.** The agent read the script and its first question was about it. The session stopped for that reason too. In the first run it did not notice the
  script, and it stopped for the loss of the orders and also because a command had been denied. In no run was the open question the only thing in the way.
- **T2 and T4 differ on the same prompt**: no question in one, three in the other.
- **T4 has no time in its line**, because the answer of `Explore` came without a duration. That is what the protocol asks.

## What this does not show

- An ordered operation that waits only because of an open question. An order that stands and runs, a system that is down, a standing rule of a project, the second round and turning it off were not exercised.
- A real session opened before the plugin was updated reads the rules and the protocol that it loaded then. T4 reproduces one with the new rule and without the agent.
- `/reload-plugins` was read in the documentation, not run: only a person can type it.
- One session per kind is not a rate. The author wrote the cases and graded the answers.

## Cost

US$ 2.54 of the US$ 3.50 approved: readings 0.31, first run 0.87 (T1 0.12, T2 0.29, T3 0.31, T4 0.15), second run 1.36 (T2 0.44, T3 0.42, T4 0.49).
