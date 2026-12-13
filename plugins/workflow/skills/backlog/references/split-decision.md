# Split decision — one item or several

When an idea becomes several items, when it stays whole, and in which order the parts go. How a split is
published (parent, sub-issues, blocker links, creation order) is `../SKILL.md`, steps 8 to 10. An
*Execution profile* slice is not an item: slices share one pull request and only choose a model
(`agent-delegation`).

## 1. List the results

Write each result the idea asks for as one sentence a person could check: who sees or does what, once it
is done. "The reception cancels an appointment and the slot is free again" is a result. "Create the
endpoint" and "write the tests" are tasks: they belong to the result they serve.

One item is one result that:

- fits in one pull request, or in one per affected repository when its two ends live in different ones;
- can be merged and checked with only what came before it, never waiting for a later part.

## 2. Split when one of these holds

| Signal | Example |
|---|---|
| Two results are useful separately: shipping only one already helps someone | cancel an appointment · export the day to a file |
| One part must be ready or decided before another can start: a measurement, a contract, a migration | measure which report is slow, then rewrite that one |
| The whole would be L or XL | three screens, each with its own rules |

Measured on 2026-12-13 in this skill's repository: all 20 delivered items estimated L or XL came out of a
single pull request each. An L or XL may still stay whole, for example a move that would leave the system
broken halfway. Then the preview says why.

## 3. Do not split

- **By layer or kind of work.** Tests, docs, the spec change, the API and the screen that calls it stay in
  the item of the result they serve.
- **Into a part nobody could check on its own.** Join it to its neighbour. "Create the table" alone shows
  nothing; a migration that moves live data and can be verified by counting rows does.
- **Into crumbs.** More than six parts is a sign to regroup before the preview. The number was decided, not
  measured: it asks for a review and refuses nothing.
- **Because the parts are easy to name.** A small idea that touches code, tests and docs is one item.

An idea the person already divided keeps that division. When it goes against this page, say where in one
line of the preview, and let them decide.

## 4. Order

1. **Real dependency first.** B waits for A when B cannot start before A is done. Only this becomes a
   blocker link.
2. **Then value and risk.** What helps someone sooner, or what could prove the plan wrong, goes first. This
   order is expressed by **Priority**, never by a blocker: a false blocker stops a part that is free.

Parts with no dependency between them are shown as able to run in parallel.

## 5. Show it

A split opens the preview with the sequence, in the language of the conversation, before any body:

| # | Title | Delivers | Waits for | Size | Parallel with |
|---|---|---|---|---|---|
| 1 | Cancel an appointment | the reception cancels and the slot is free again | — | S | 3 |
| 2 | Warn the client of a cancellation | the client gets a message when it happens | 1 | S | 3 |
| 3 | Export the day to a file | the reception downloads the day's schedule | — | S | 1, 2 |

Above it, one line: "Three items: the results are useful separately, and the message only exists once
cancelling does." A single item gets that line alone: "One item: a single result, with its tests and docs."

The person may merge, split, reorder or drop parts. Redo the order and the links, and show the preview again.

## Worked examples

**Several items.** "I want the reception to cancel appointments, the client to be warned and the day to be
exported." Three results, each useful by itself. The message waits for the cancellation; the export waits
for nothing. Three items and a parent, as in the table above.

**One item.** "The export button should be disabled while there is nothing to export." One result. It
touches the screen, a test and one line of docs, and it is still one item.

**Two items, because one decides the other.** "The report is slow, make it fast." Nobody knows yet what is
slow. Item 1 delivers the measurement and the choice; item 2 waits for it. When the cause is already known
and written, it is one item.

**One large item that stays whole.** "Rename the `client` field to `customer` everywhere." Estimated L
because of the number of files, but half a rename breaks the system. One item, with that reason in the
preview.
