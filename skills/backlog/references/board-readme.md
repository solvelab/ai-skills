# How to read this board

Every change starts as an issue here. A card moves one column at a time, and finished cards stay on the board.

## Views

| View | What it answers |
|---|---|
| Backlog | What is alive? Everything that is not {done}, by column |
| Priority board | What matters most? The same cards, with one lane per {priority} |
| Up next | What can be picked up now? Only {default} and {ready}, by {priority} |
| Delivered | What has shipped? Only issues closed as completed; what was cancelled stays in {done} and is not listed here |

## Columns

| Column | Meaning |
|---|---|
| {default} | Registered, not checked for execution yet |
| {ready} | Has goal, scope and acceptance criteria; can be executed |
| {in_progress} | The plan is approved and the work has started |
| {review} | The pull request is open, waiting for review and merge |
| {done} | The issue is closed |

A card with an open *blocked by* link waits for the other issue, whatever its column.

## {priority}

Urgent, High, Medium and Low, in this order. It comes from how many people or repositories the problem reaches and from what the request asked for. When in doubt, Medium. A card may have no priority.

## {size} and {estimate}

{size} goes from XS to XL and follows the number of files and repositories touched and the number of requirements. {estimate} is the same idea as a number. Both help choose what to do next; neither is a deadline. A parent issue has none, because its parts carry them.
