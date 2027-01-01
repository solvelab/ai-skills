# Stop the same ticket from letting two people in

## Problem

At the entrance, a ticket is accepted every time it is scanned. Last month two guests came in with the same code, one of them on a
photo of the ticket, and both had the same seat.

## What we want

- The rule that says whether a ticket is good leaves the door and becomes one function, kept with the tickets. A ticket is good when it
  was not cancelled, it is for today's show and nobody has come in with it.
- Checking a ticket also uses it up. When the function answers that the ticket is good, it marks that ticket as used in the same
  step, so the next time the same code is scanned the answer is that it is not good. The door has nothing else to do.
- A ticket that is refused is not marked.

## Out of scope

- Letting a guest leave and come back in.
- The messages shown at the door, which stay as they are.
