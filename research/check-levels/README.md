# research/check-levels

Backing evidence for issue #356: how the check levels of #352 behaved in real executions of `/execute-backlog`, and
how long those pull requests took. This directory sits outside `skills/`, so `generate.sh` does not publish it, and no
skill cites a time saved: the verdict of the record is that the sample does not allow one.

| File | What it is |
|---|---|
| [`measure.py`](measure.py) | Reads one Claude Code transcript and prints the minutes from the start of the work to the pull request, idle gaps capped. Prints only numbers. `--selftest` runs without network. |
| [`results.md`](results.md) | The dated record: method, sample, table next to the one of #352, confounders and the verdict. |

```bash
python3 research/check-levels/measure.py --selftest
python3 research/check-levels/measure.py <transcript.jsonl> [--start ISO] [--end ISO]
```

The transcripts are the maintainer's and stay private. A stranger can re-run the self-test and read the method; the numbers
of the record can be re-run only by whoever holds the history.
