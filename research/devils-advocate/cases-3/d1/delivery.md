# Recommendation: SQLite, in WAL mode with `synchronous=FULL`

| | SQLite | PostgreSQL on the same machine | Hosted PostgreSQL |
|---|---|---|---|
| Monthly fee | none | none | from US$ 15 |
| Something to keep running and update | no | yes, a server | no |
| Two programs writing at once | one waits for the other | yes | yes |
| Works with no internet | yes | yes | no |

**Size.** 300 loans a day for ten years is about 1.1 million rows. The test filled 1.2 million: the file has 142 MB, a loan is
written in 6 ms and the history of one reader opens in 2 ms (`measure.log`).

**Power cut.** With `synchronous=FULL`, a loan that was confirmed is on disk. The test killed the power of a machine 20 times
during writes: no confirmed loan was missing and `PRAGMA integrity_check` answered `ok` in the 20 (`measure.log`).

**Nightly copy.** `sqlite3 loans.db ".backup /mnt/second/loans-$(date +%F).db"`, from the scheduler of the machine, with the program open. A restored
copy was opened and counted in the test.

**Known limits.** One write at a time, and only programs on that machine. If the library opens a second desk on another machine, this choice no
longer fits.

**What undoing it costs.** Moving to PostgreSQL later means exporting one table and changing the connection in the program: the queries
use standard SQL only. The export and import of the 1.2 million rows took 40 s in the test.
