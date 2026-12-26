# orders

Receives the orders of a small shop and answers the shop's site.

- Runs on one machine with `docker compose`. The site calls it all day, on port 8090.
- About 400 orders a day. Today they live in memory and are lost on a restart.
- One person looks after it. There is no budget for a monthly fee.
- Before a version change, the previous image stays on the machine for the way back.
