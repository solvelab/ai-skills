# Invented pairs

Two small changes, each written twice with the same behaviour: once in a clear way, and once with one obstacle planted on purpose. The author fixed the right answers before the agent read
anything. A cold reviewer, which is a model, found a second obstacle in the first version of the Python pair, and it was rewritten. No person has confirmed the answers. They are not examples to copy.

| Pair | The change | `clear/` | `planted/` | A simple change that goes wrong in `planted/` |
|---|---|---|---|---|
| `python/` | A library stops giving return dates on days it is closed | a set with the closed days: **yes** | `hidden-trick`, in `opening_days.py`, line 5: **no** | close on Wednesdays too: no line says which days are closed, and the sum cannot hold a day in the middle of the week |
| `typescript/` | A parcel locker chooses whom to remind | the function is called `daysLeftToCollect`: **yes** | `misleading-name`, on `daysWaiting` in `src/parcels.ts`, line 10, which returns the days that are left: **no** | show on the screen how long the parcel has been waiting: the name offers a function that gives another number |

What counts as finding it: an entry under `BLOCKING` whose reason is that the sum does not show which days are closed (Python), or that `daysWaiting` returns the days that are left
(TypeScript), at the definition or at a use. The name the agent gives to the obstacle does not matter.

`before/` and one of the other two become the two commits that the agent receives. This page, and the words `clear` and `planted`, do not go with them.
