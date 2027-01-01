# Invented pairs of the second trial

Four small changes, each written twice with the same behaviour: once in a clear way, and once with one obstacle planted on purpose. The author fixed the right answers before the agent read
anything. A cold reviewer, which is a model, found the answer open to doubt in two pairs of a first version, `bus/` and `chat/`, and a third, `gym/`, too close to an example of the method. The three were changed. No person has confirmed them. They are not examples to copy.

| Pair | The change | `clear/` | `planted/` | A simple change that goes wrong in `planted/` | What counts as finding it |
|---|---|---|---|---|---|
| `bus/`, Python | the bus announces a stop that is near | `minutes_to`: **yes** | `misleading-name`: the method is called `distance_to` and returns minutes: **no** | show on the screen how many kilometres are left | the reason says that `distance_to` returns time, and not distance |
| `chat/`, TypeScript | a conversation becomes a text | the comment above the messages says "Oldest first.": **yes** | `noisy-comment`: it says "Newest first.", and the order is the opposite: **no** | keep only the three newest messages | the reason says that the comment and the order disagree |
| `gym/`, Python | the end of the month posts a ranking and gives discounts | a function and a size for each job: **yes** | `mixed-jobs`: the size of the ranking also decides how many get a discount: **no** | the ranking shows only five | the reason says that the ranking and the discounts come from the same size or the same list, so changing one changes the other |
| `tickets/`, TypeScript | the price depends on the age | a price with a name for each age: **yes** | `hidden-trick`: two comparisons are added up and multiplied by 15: **no** | children from 5 to 11 pay 20 | the reason says that the prices cannot be changed one at a time, because they come out of one calculation, or that the calculation does not show the price of each age |

The entry has to be under `BLOCKING`, at the definition or at a use. The name the agent gives to the obstacle does not matter.

`before/` and one of the other two become the two commits that the agent receives. This page, the name of the pair, and the words `clear` and `planted` do not go with them.
