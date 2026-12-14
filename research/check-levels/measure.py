#!/usr/bin/env python3
"""Time from the start of work on an item to the pull request, from one Claude Code transcript (#356).

    measure.py FILE [--start ISO] [--end ISO] [--cap SECONDS]
    measure.py --selftest

Reads one .jsonl transcript (a session, or one subagent). Counts the time between consecutive lines of the
transcript, each gap capped at --cap seconds (default 600, the idle cap of #352), from --start (default: the
first line) to --end (default: the first Bash call that runs `gh pr create`). Prints two numbers: capped
minutes and wall-clock minutes, plus how many gaps were capped. The size of the pull request comes from
`gh pr view N --json additions,deletions`, not from here.

Lines flagged `isSidechain` are skipped unless the file is itself a subagent transcript, so a session's
numbers are its own conversation, as in #352. It never prints text, paths, names or ids: only numbers.
EXIT STATUS  0 printed, 1 selftest failed, 2 usage or no `gh pr create` and no --end.
"""
import argparse, json, sys, tempfile
from datetime import datetime
from pathlib import Path


def stamp(s):
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except (AttributeError, ValueError):
        return None


def measure(path, start=None, end=None, cap=600):
    lines = []
    for raw in Path(path).read_text(encoding="utf-8", errors="replace").split("\n"):
        try:
            o = json.loads(raw)
        except ValueError:
            continue
        t = stamp(o.get("timestamp")) if isinstance(o, dict) else None
        if t is not None and not (o.get("isSidechain") and "subagents" not in str(path)):
            lines.append((t, o))
    lines.sort(key=lambda x: x[0])
    if end is None:
        for t, o in lines:
            c = (o.get("message") or {}).get("content") if isinstance(o.get("message"), dict) else None
            if any(isinstance(b, dict) and b.get("type") == "tool_use"
                   and isinstance(b.get("input"), dict) and "gh pr create" in str(b["input"].get("command", ""))
                   for b in (c if isinstance(c, list) else [])):
                end = t
                break
    if end is None:
        return None
    ts = [t for t, _ in lines if (start or 0) <= t <= end]
    gaps = [b - a for a, b in zip(ts, ts[1:])]
    return sum(min(g, cap) for g in gaps) / 60, (ts[-1] - ts[0]) / 60 if ts else 0, sum(g > cap for g in gaps)


def selftest():
    def rec(ts, cmd=None):
        c = [{"type": "tool_use", "name": "Bash", "input": {"command": cmd}}] if cmd else []
        return {"timestamp": ts, "type": "assistant", "message": {"content": c}}
    odd = {"timestamp": "2026-01-01T10:00:30Z", "message": {"content": [{"type": "tool_use", "input": "gh pr create"}]}}
    rows = [rec("2026-01-01T10:00:00Z"), odd, rec("2026-01-01T10:02:00Z"), rec("2026-01-01T10:32:00Z"),
            rec("2026-01-01T10:33:00Z", "gh pr create --title x"), rec("2026-01-01T11:00:00Z", "gh pr create")]
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "s.jsonl"
        p.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n", encoding="utf-8")
        a = measure(p)
        b = measure(p, start=stamp("2026-01-01T10:02:00Z"))
        c = measure(p, end=stamp("2026-01-01T10:02:00Z"))
        p.write_text(json.dumps(rec("2026-01-01T10:00:00Z")) + '\n{"timestamp": "bad"}\n[1]\n{"timestamp": 5}\n', encoding="utf-8")
        n = measure(p)
    checks = {"capped: 2 + 10 + 1 min": a == (13.0, 33.0, 1), "start moves the window": b == (11.0, 31.0, 1),
              "explicit end": c == (2.0, 2.0, 0), "no gh pr create, no end; bad timestamps and shapes skipped": n is None}
    for k, v in checks.items():
        print(("ok    " if v else "FAIL  ") + k)
    return 0 if all(checks.values()) else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--start"), ap.add_argument("--end")
    ap.add_argument("--cap", type=int, default=600)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not a.file or not Path(a.file).is_file():
        ap.error("a transcript file is required")
    r = measure(a.file, stamp(a.start) if a.start else None, stamp(a.end) if a.end else None, a.cap)
    if r is None:
        print("no `gh pr create` call found and no --end", file=sys.stderr)
        return 2
    print(f"capped {r[0]:.1f} min, wall {r[1]:.1f} min, gaps capped {r[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
