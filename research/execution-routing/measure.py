#!/usr/bin/env python3
"""Report what each `/execute-backlog` run cost, by model, split between the calling conversation
and its subagents, from Claude Code's local transcripts, so runs before and after tier routing
(#317) can be compared.

    measure.py [--root DIR] [--since YYYY-MM-DD] [--until YYYY-MM-DD] [--issue N]... [--by-work] [--markdown|--json]
    measure.py --selftest

Output 1 is one row per execution (date, opaque run id, issue, cost in the conversation, cost in
subagents, total, agent calls, how many had no model stated, median prompt size of the conversation).
Output 2 aggregates by where (main / subagent) and model: API messages, tokens by kind, cost, share.
With --by-work, output 3 splits what the conversation (never the subagents) spent by kind of work:
operation, mixed (an operation that also writes a file in the same call), validation, edit, agent,
read, text (a message with no tool call), other; columns are
messages, cost, share and the cache read, cache write and output parts of the cost. A message with
several tool calls takes the first kind in this order: edit, agent, mixed, validation, operation, read, other.

An execution starts at a main-conversation line that is the `/execute-backlog` command or a `Skill`
tool call for it (the command followed at once by the call for the same issue is one execution) and
lasts until the next start or the end of the file. A subagent belongs to the execution whose interval
holds its first line. One API message is written as several lines with the same id; each id is counted
once across the whole run, in the first execution that holds it.

EXIT STATUS
    0  report printed (also when no execution was found, which is said plainly)
    1  --selftest failed
    2  wrong usage, or a --root that does not exist

WHAT IT DOES NOT COVER
    - Prices are the table below, read on one date; a model absent from it is shown as unpriced and
      the total is flagged partial, never counted as free. The 1M-context surcharge, if any, is not read.
    - Transcripts rotated away, or a session cleared mid-run, are invisible: cost is only what is on disk.
    - `--issue` matches the number only. Point --root at one project's directory to keep repositories apart.
    - --by-work guesses the kind of a Bash command with a regular expression over it, so the split is
      approximate; `mixed` does not say how much of the call was writing. A message of an
      unpriced model is left out of that table, which is then flagged partial, never counted as free.
    - It never prints or stores conversation text, project names, paths, session ids, branch names or
      agent descriptions. A run is named only by an opaque id.
"""

from __future__ import annotations

import argparse
import bisect
import collections
import contextlib
import hashlib
import io
import json
import re
import statistics
import sys
import tempfile
from datetime import datetime
from pathlib import Path

INF = float("inf")
#: Source: https://platform.claude.com/docs/en/about-claude/pricing.md, read on 2026-12-25.
#: USD per million tokens: input, 5m cache write, 1h cache write, cache read, output. Each entry is a
#: list of (largest prompt the tier covers, prices); prompt = input + cache read + cache creation.
PRICES = {
    "claude-fable-5-2": [(INF, (8, 10, 16, 0.20, 40))],
    "claude-fable-5-1": [(INF, (10, 12.50, 20, 0.25, 50))],
    "claude-opus-5-6": [(INF, (4, 5, 8, 0.20, 20))],
    "claude-opus-5-5": [(INF, (4, 5, 8, 0.20, 20))],
    "claude-sonnet-5-6": [(INF, (2, 2.50, 4, 0.10, 10))],
    "claude-sonnet-5-5": [(INF, (2, 2.50, 4, 0.10, 10))],
    "claude-haiku-5-5": [(100_000, (0.10, 0.125, 0.20, 0.01, 0.50)), (INF, (0.50, 0.625, 1, 0.05, 2.50))],
}
CMD = re.compile(r"<command-name>\s*/?(?:[\w.-]+:)?execute-backlog\s*</command-name>")
ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)


#: --by-work: a regular expression guesses the kind of a Bash command, first match wins.
OPS = re.compile(r"\b(git (push|commit|add|switch|checkout|pull|fetch|status|log|branch|merge)|gh |move-card"
                 r"|mantis-notify|mydaily-checkpoint|docker|kubectl|ssh |helm|curl )")
CHK = re.compile(r"(pytest|npm (test|run|ci)|npx|tsc|ruff|mypy|validate|selftest|openspec|cargo|go test|make "
                 r"|playwright|vitest)")
EDT = re.compile(r"(cat >|<<'?EOF|sed -i|tee |\.write\()")
#: An operation that also writes a file in the same call (code, or the text of a commit) is told apart: "mixed".
WRT = re.compile(r"(sed -i|\.write\(|write_text|cat >|tee )")
#: Kind of a message with several tool calls: the first of these that any call has.
WORK_ORDER = ("edit", "agent", "mixed", "validation", "operation", "read", "other")


def kind_of(name: str, inp) -> str:
    """Kind of work of one tool call; the command text is read here and never kept."""
    if name in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
        return "edit"
    if name in ("Agent", "Task", "SendMessage"):
        return "agent"
    if name == "Bash":
        cmd = str(inp.get("command", "")) if isinstance(inp, dict) else ""
        if OPS.search(cmd) and WRT.search(cmd):
            return "mixed"
        return ("operation" if OPS.search(cmd) else "validation" if CHK.search(cmd)
                else "edit" if EDT.search(cmd) else "read")
    return "read" if name in ("Read", "Grep", "Glob", "Skill", "ToolSearch") else "other"


def tier(model: str, prompt: int) -> "tuple | None":
    """Prices (USD per million tokens) of the tier that covers this prompt size, or None if unpriced."""
    for limit, p in PRICES.get(model, ()):
        if prompt <= limit:
            return p
    return None


def price(model: str, i: int, w5: int, w1: int, cr: int, out: int) -> "float | None":
    """USD for one API message, or None when the model is not in the table."""
    p = tier(model, i + w5 + w1 + cr)
    return None if p is None else (i * p[0] + w5 * p[1] + w1 * p[2] + cr * p[3] + out * p[4]) / 1e6


def lines(path: Path, stats: dict):
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        stats["unreadable"] += 1
        return
    for raw in text.split("\n"):  # never splitlines(): JSON text may hold a raw U+2028
        if not raw.strip():
            continue
        try:
            o = json.loads(raw)
        except ValueError:
            o = None
        if isinstance(o, dict):
            yield o
        else:
            stats["malformed"] += 1


def when(o: dict) -> "datetime | None":
    try:
        return datetime.fromisoformat(o["timestamp"].replace("Z", "+00:00"))
    except (KeyError, AttributeError, TypeError, ValueError):
        return None


def issue_of(args: str) -> str:
    """A number standing alone, `#n` or `.../issues/n`; digits in a name or a longer number are not one."""
    m = re.search(r"(?:/issues/|#|^|\s)(\d{1,6})(?=$|[\s.,;:)])", args)
    return m.group(1) if m else "?"


def start_of(o: dict) -> "tuple[str, str] | None":
    """('a', issue) for the command line, ('b', issue) for a Skill tool call, else None."""
    m = o.get("message")
    c = m.get("content") if isinstance(m, dict) else None
    if o.get("type") == "user" and not o.get("isSidechain"):
        text = c if isinstance(c, str) else " ".join(
            b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text"
        ) if isinstance(c, list) else ""
        if CMD.search(text):
            a = ARGS.search(text)
            return "a", issue_of(a.group(1) if a else "")
    if o.get("type") == "assistant" and isinstance(c, list):
        for b in c:
            if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") == "Skill":
                inp = b.get("input") if isinstance(b.get("input"), dict) else {}
                s = inp.get("skill")
                if isinstance(s, str) and (s == "execute-backlog" or s.endswith(":execute-backlog")):
                    return "b", issue_of(str(inp.get("args") or ""))
    return None


def api_message(o: dict) -> "tuple[str, tuple] | None":
    """(message id, (model, input, 5m write, 1h write, cache read, output)); synthetic is skipped."""
    m = o.get("message")
    if o.get("type") != "assistant" or not isinstance(m, dict) or not m.get("id") \
            or not isinstance(m.get("usage"), dict):
        return None
    model = str(m.get("model") or "")
    if model == "<synthetic>":
        return None
    u = m["usage"]
    n = lambda k: int(u.get(k) or 0)  # noqa: E731
    cc, split = n("cache_creation_input_tokens"), u.get("cache_creation")
    w1 = min(cc, int(split.get("ephemeral_1h_input_tokens") or 0)) if isinstance(split, dict) else 0
    return m["id"], (re.sub(r"-\d{8}$", "", model), n("input_tokens"), cc - w1, w1,
                     n("cache_read_input_tokens"), n("output_tokens"))


def load(root: Path, stats: dict) -> dict:
    """session dir -> {starts, api: [(ts, id, msg)], kinds: {id: {kind}}, subs: [{ts, api, named}]}."""
    sessions, not_named = {}, {}
    for p in sorted(root.rglob("*.jsonl")):
        is_sub = p.parent.name == "subagents"
        key = p.parent.parent if is_sub else p.with_suffix("")
        s = sessions.setdefault(key, {"starts": [], "api": [], "kinds": {}, "subs": []})
        sub = None
        if is_sub:
            try:
                call = json.loads(p.with_suffix(".meta.json").read_text(encoding="utf-8")).get("toolUseId")
            except (OSError, ValueError, AttributeError):
                call = None
            sub = {"ts": None, "api": [], "call": call}
            s["subs"].append(sub)
        for o in lines(p, stats):
            ts = when(o)
            if ts is None:
                continue
            if sub is not None and sub["ts"] is None:
                sub["ts"] = ts
            st = None if is_sub else start_of(o)
            if st:
                last = s["starts"][-1] if s["starts"] else None
                if st[0] == "b" and last and last["via"] == "a" and last["issue"] == st[1]:
                    last["via"] = "ab"
                else:
                    s["starts"].append({"via": st[0], "issue": st[1], "ts": ts, "raw": str(o["timestamp"])})
            content = o["message"].get("content") if isinstance(o.get("message"), dict) else None
            mid = o["message"].get("id") if o.get("type") == "assistant" and isinstance(o.get("message"), dict) else None
            if sub is None and mid:  # one message is several lines: its kinds are the union over them
                kinds = s["kinds"].setdefault(mid, set())
            for b in content if isinstance(content, list) else ():
                if isinstance(b, dict) and b.get("type") == "tool_use" and b.get("name") in ("Agent", "Task"):
                    not_named[b.get("id")] = not (b.get("input") or {}).get("model")
                if sub is None and mid and isinstance(b, dict) and b.get("type") == "tool_use":
                    kinds.add(kind_of(b.get("name"), b.get("input")))
            am = api_message(o)
            if am:
                (s["api"] if sub is None else sub["api"]).append((ts, *am))
    for s in sessions.values():
        for sub in s["subs"]:  # the call says whether a model was stated; the meta's flag is often absent
            sub["named"] = not_named.get(sub["call"])
    return sessions


def executions(sessions: dict) -> list:
    """Each message id is counted once, in the first execution that holds it: a forked session copies lines."""
    out, seen = [], set()

    def fresh(mid: str) -> bool:
        return not (mid in seen or seen.add(mid))

    for key, s in sessions.items():
        starts = sorted(s["starts"], key=lambda x: x["ts"])
        times = [x["ts"] for x in starts]
        ex = [dict(x, run=hashlib.sha256((key.name + x["raw"]).encode()).hexdigest()[:8], main=[], work=[], subs=[])
              for x in starts]
        for ts, mid, m in s["api"]:
            i = bisect.bisect_right(times, ts) - 1
            if i >= 0 and fresh(mid):
                ex[i]["main"].append(m)
                ks = s["kinds"].get(mid, ())
                ex[i]["work"].append((next((k for k in WORK_ORDER if k in ks), "text"), m))
        for sub in s["subs"]:
            i = bisect.bisect_right(times, sub["ts"]) - 1 if sub["ts"] else -1
            if i >= 0:
                ex[i]["subs"].append(dict(sub, api=[m for _, mid, m in sub["api"] if fresh(mid)]))
        out += ex
    return sorted(out, key=lambda e: e["raw"])


def by_work(execs: list) -> dict:
    """The conversation's cost by kind of work; an unpriced model's messages are left out and flagged."""
    agg, partial = collections.defaultdict(lambda: dict(messages=0, cost=0.0, cache_read_cost=0.0,
                                                        cache_write_cost=0.0, output_cost=0.0)), False
    for e in execs:
        for kind, (model, i, w5, w1, cr, out) in e["work"]:
            p = tier(model, i + w5 + w1 + cr)
            if p is None:
                partial = True
                continue
            a = agg[kind]
            a["messages"] += 1
            a["cost"] += price(model, i, w5, w1, cr, out)
            a["cache_read_cost"] += cr * p[3] / 1e6
            a["cache_write_cost"] += (w5 * p[1] + w1 * p[2]) / 1e6
            a["output_cost"] += out * p[4] / 1e6
    total = sum(a["cost"] for a in agg.values())
    return {"kinds": [dict(a, kind=k, share=a["cost"] / total * 100 if total else None)
                      for k, a in sorted(agg.items(), key=lambda x: -x[1]["cost"])],
            "partial": partial}


def report(execs: list, stats: dict) -> dict:
    agg = collections.defaultdict(lambda: dict(messages=0, input=0, cache_write=0, cache_read=0,
                                               output=0, cost=0.0, priced=True))
    rows = []
    for e in execs:
        cost, partial = {"main": 0.0, "subagent": 0.0}, False
        for where, api in [("main", e["main"])] + [("subagent", s["api"]) for s in e["subs"]]:
            for model, i, w5, w1, cr, out in api:
                c, a = price(model, i, w5, w1, cr, out), agg[(where, model)]
                a["messages"] += 1
                a["input"] += i
                a["cache_write"] += w5 + w1
                a["cache_read"] += cr
                a["output"] += out
                if c is None:
                    a["priced"], partial = False, True
                else:
                    a["cost"] += c
                    cost[where] += c
        prompts = [m[1] + m[2] + m[3] + m[4] for m in e["main"]]
        rows.append(dict(date=e["raw"][:10], run=e["run"], issue=e["issue"], main=cost["main"],
                         subagent=cost["subagent"], total=cost["main"] + cost["subagent"],
                         agents=len(e["subs"]), not_named=sum(s["named"] is True for s in e["subs"]),
                         meta_unknown=sum(s["named"] is None for s in e["subs"]),
                         median_prompt=int(statistics.median(prompts)) if prompts else 0, partial=partial))
    total = sum(a["cost"] for a in agg.values())
    table = [dict(a, where=w, model=m, cost=a["cost"] if a["priced"] else None,
                  share=a["cost"] / total * 100 if a["priced"] and total else None)
             for (w, m), a in sorted(agg.items())]
    return {"executions": rows, "aggregate": table, "partial": any(r["partial"] for r in rows),
            "malformed": stats["malformed"], "unreadable": stats["unreadable"]}


def grid(head: list, rows: list, md: bool) -> str:
    cells = [head] + [[str(c) for c in r] for r in rows]
    if md:
        out = ["| " + " | ".join(r) + " |" for r in cells]
        return "\n".join(out[:1] + ["|" + "---|" * len(head)] + out[1:])
    w = [max(len(r[i]) for r in cells) for i in range(len(head))]
    return "\n".join("  ".join(c.ljust(w[i]) for i, c in enumerate(r)).rstrip() for r in cells)


def render(rep: dict, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(rep, indent=2)
    if not rep["executions"]:
        return "no execution found"
    md, usd = fmt == "markdown", lambda x: "unpriced" if x is None else f"${x:.2f}"  # noqa: E731
    first = grid(["date", "run", "issue", "main", "subagents", "total", "agent calls", "model not named",
                  "meta unknown", "median prompt (main)"],
                 [[r["date"], r["run"], r["issue"], usd(r["main"]), usd(r["subagent"]),
                   usd(r["total"]) + ("*" if r["partial"] else ""), r["agents"], r["not_named"],
                   r["meta_unknown"], f"{r['median_prompt']:,}"] for r in rep["executions"]], md)
    second = grid(["where", "model", "messages", "input", "cache write", "cache read", "output", "cost",
                   "share"],
                  [[a["where"], a["model"], a["messages"], f"{a['input']:,}", f"{a['cache_write']:,}",
                    f"{a['cache_read']:,}", f"{a['output']:,}", usd(a["cost"]),
                    "-" if a["share"] is None else f"{a['share']:.1f}%"] for a in rep["aggregate"]], md)
    parts = [first, second]
    if "work" in rep:
        w = rep["work"]
        parts.append(grid(["kind", "messages", "cost", "share", "cache read cost", "cache write cost",
                           "output cost"],
                          [[a["kind"], a["messages"], usd(a["cost"]),
                            "-" if a["share"] is None else f"{a['share']:.1f}%", usd(a["cache_read_cost"]),
                            usd(a["cache_write_cost"]), usd(a["output_cost"])] for a in w["kinds"]], md))
    notes = [f"total ${sum(r['total'] for r in rep['executions']):.2f} over {len(rep['executions'])} executions"]
    if rep["partial"]:
        notes.append("* partial: some model is unpriced, its tokens are counted but not its cost")
    if rep.get("work", {}).get("partial"):
        notes.append("by work is partial: messages of an unpriced model are left out of it")
    if rep["malformed"] or rep["unreadable"]:
        notes.append(f"skipped {rep['malformed']} malformed lines, {rep['unreadable']} unreadable files")
    return "\n\n".join(parts + ["\n".join(notes)])


def build(root: Path, since=None, until=None, issues=(), work=False) -> dict:
    stats = {"malformed": 0, "unreadable": 0}
    execs = [e for e in executions(load(root, stats))
             if (not since or e["raw"][:10] >= since) and (not until or e["raw"][:10] <= until)
             and (not issues or e["issue"] in issues)]
    rep = report(execs, stats)
    if work:
        rep["work"] = by_work(execs)
    return rep


def selftest() -> int:
    M, checks, fails = "SECRETMARK", [0], []

    def check(name: str, ok: bool) -> None:
        checks[0] += 1
        print(("ok    " if ok else "FAIL  ") + name)
        if not ok:
            fails.append(name)

    near = lambda a, b: a is not None and abs(a - b) < 1e-9  # noqa: E731
    T = lambda d, t: f"2026-{d}T{t}Z"  # noqa: E731
    M1 = (10**6,) * 5  # 1M of each kind: the cost is the sum of the five prices on the source page
    check("Opus 5.6 and Sonnet 5.6 are priced: 37.20 and 18.60 for 1M tokens of each kind",
          near(price("claude-opus-5-6", *M1), 4 + 5 + 8 + 0.20 + 20)
          and near(price("claude-sonnet-5-6", *M1), 2 + 2.50 + 4 + 0.10 + 10))
    base = lambda ts, typ, **kw: dict(type=typ, timestamp=ts, uuid="u-" + M, cwd="/x/" + M,  # noqa: E731
                                      gitBranch="br-" + M, **kw)
    text = [{"type": "text", "text": M + "\u2028"}]
    skill = lambda args: [{"type": "tool_use", "name": "Skill",  # noqa: E731
                           "input": {"skill": "ai-skills-workflow:execute-backlog", "args": args}}]

    calls = [{"type": "tool_use", "name": "Agent", "id": "with-model", "input": {"model": "sonnet", "prompt": M}},
             {"type": "tool_use", "name": "Agent", "id": "without-model", "input": {"prompt": M}}]

    def asst(ts, mid, model, pieces=None, i=0, o=0, cr=0, w5=0, w1=0):
        u = dict(input_tokens=i, output_tokens=o, cache_read_input_tokens=cr,
                 cache_creation_input_tokens=w5 + w1,
                 cache_creation=dict(ephemeral_5m_input_tokens=w5, ephemeral_1h_input_tokens=w1))
        return [base(ts, "assistant", message=dict(id=mid, model=model, usage=u, content=c))
                for c in (pieces or [text])]

    user = lambda ts, args: base(ts, "user", message=dict(  # noqa: E731
        role="user", content=f"<command-name>/ai-skills-workflow:execute-backlog</command-name>"
                             f"<command-args>{args}</command-args> {M}"))

    def put(path: Path, records: list, raw: str = "") -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(json.dumps(o, ensure_ascii=False) for o in records) + "\n"
                        + (raw + "\n" if raw else ""), encoding="utf-8")

    def sub(project: Path, sid: str, aid: str, records: list, meta=None) -> None:
        put(project / sid / "subagents" / f"agent-{aid}.jsonl", records)
        if meta is not None:
            (project / sid / "subagents" / f"agent-{aid}.meta.json").write_text(
                json.dumps(dict(meta, description=M, agentType="x")))

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "empty").mkdir()
        P = root / ("project-" + M)
        s1, s2, s3 = ("s1-" + M, "s2-" + M, "s3-" + M)
        put(P / (s1 + ".jsonl"), [
            user(T("11-20", "10:00:00"), "#42 " + M),
            *asst(T("11-20", "10:00:01"), "mA", "claude-opus-5-5", [skill("42"), calls], i=1000, o=500),
            *asst(T("11-20", "10:01:00"), "m1", "claude-opus-5-5", cr=10**6, w5=10**6, w1=10**6),
            *asst(T("11-20", "10:02:00"), "syn", "<synthetic>", i=10**9),
        ])
        sub(P, s1, "a", asst(T("11-20", "10:05:00"), "sa", "claude-sonnet-5-5", [text] * 3, i=10**6, o=10**6),
            dict(spawnDepth=1, toolUseId="with-model"))
        sub(P, s1, "b", asst(T("11-20", "10:06:00"), "sa", "claude-sonnet-5-5", i=10**6, o=10**6)
            + asst(T("11-20", "10:06:01"), "h1", "claude-haiku-5-5-20261001", i=100000)
            + asst(T("11-20", "10:06:02"), "h2", "claude-haiku-5-5", i=100001),
            dict(spawnDepth=1, toolUseId="with-model"))
        sub(P, s1, "c", asst(T("11-20", "10:07:00"), "mx", "claude-mystery-9", i=5000),
            dict(spawnDepth=2, toolUseId="without-model"))
        sub(P, s1, "d", asst(T("11-20", "10:08:00"), "od", "claude-opus-5-5", i=250000))
        put(P / (s2 + ".jsonl"), [
            user(T("11-25", "09:00:00"), "https://github.com/o/r2/issues/77"),
            *asst(T("11-25", "09:01:00"), "p1", "claude-opus-5-5", i=10**6),
            *asst(T("11-25", "09:30:00"), "k1", "claude-opus-5-5", [skill("#88")]),
            *asst(T("11-25", "09:31:00"), "p2", "claude-sonnet-5-5", o=10**6),
            user(T("11-25", "10:00:00"), "please"),
        ], raw="{not json")
        sub(P, s2, "e", asst(T("11-25", "09:10:00"), "se", "claude-opus-5-5", o=100000), dict(spawnDepth=1))
        sub(P, s2, "f", asst(T("11-25", "09:40:00"), "sf", "claude-sonnet-5-5", i=10**6), dict(spawnDepth=1))
        put(P / (s3 + ".jsonl"), asst(T("12-01", "10:00:00"), "k2", "claude-opus-5-5", [skill("55")]))

        # sorts before every session and has no execution: a copied message must not be lost to it
        put(P / ("a0-" + M + ".jsonl"), asst(T("11-20", "10:01:00"), "m1", "claude-opus-5-5", cr=10**6, w5=10**6, w1=10**6))

        rep = build(root)
        by = {r["issue"]: r for r in rep["executions"]}
        r42 = by.get("42", {})
        check("command followed by Skill call is one execution; five executions in all",
              [r["issue"] for r in rep["executions"]].count("42") == 1 and len(rep["executions"]) == 5)
        check("issue from number, #n, URL and none", set(by) == {"42", "55", "77", "88", "?"})
        check("issue: owner/repo#n ignores digits in the name, a longer number is not an issue",
              [issue_of(x) for x in ("o/r2#42", "v2 rollout, issue 42", "call 5511999990000 back", "7 now")]
              == ["42", "42", "?", "7"])
        check("main cost of 42: duplicated pieces counted once, a forked copy outside any execution ignored, 5m and 1h cache writes priced apart",
              near(r42.get("main"), 13.214))
        check("subagent cost of 42: same id in two files counted once, Haiku priced at both sides of 100,000",
              near(r42.get("subagent"), 13.0600005))
        check("42 has 4 agent calls, 1 not named, 1 without meta", (r42.get("agents"), r42.get("not_named"),
              r42.get("meta_unknown")) == (4, 1, 1))
        check("main median prompt ignores <synthetic>", r42.get("median_prompt") == 1500500)
        check("unknown model flags the execution and the total as partial",
              r42.get("partial") is True and rep["partial"] is True and not by["77"]["partial"])
        r42r = build(root, issues=("42",))
        agg = {(a["where"], a["model"]): a for a in r42r["aggregate"]}
        check("unknown model: tokens counted, cost unpriced, nested subagent counted once as subagent",
              agg[("subagent", "claude-mystery-9")]["input"] == 5000 and agg[("subagent", "claude-mystery-9")]["cost"] is None
              and agg[("subagent", "claude-mystery-9")]["messages"] == 1)
        check("<synthetic> absent, main Opus has 2 messages, dated Haiku folds into its base",
              not any(m == "<synthetic>" for _, m in agg) and agg[("main", "claude-opus-5-5")]["messages"] == 2
              and agg[("subagent", "claude-haiku-5-5")]["messages"] == 2)
        check("Sonnet subagent: 1 message, cost 12.00", agg[("subagent", "claude-sonnet-5-5")]["messages"] == 1
              and near(agg[("subagent", "claude-sonnet-5-5")]["cost"], 12.0))
        check("two executions in one session split at the second start, subagents attributed by time",
              near(by["77"]["main"], 4.0) and near(by["77"]["subagent"], 2.0)
              and near(by["88"]["main"], 10.0) and near(by["88"]["subagent"], 2.0) and by["77"]["agents"] == 1)
        check("execution without a number has issue ? and costs nothing", near(by["?"]["total"], 0.0))
        check("malformed line skipped and counted, a raw U+2028 inside a line is not one", rep["malformed"] == 1)
        ids = lambda **kw: sorted(r["issue"] for r in build(root, **kw)["executions"])  # noqa: E731
        check("--since filters on the start date", ids(since="2026-11-30") == ["55"])
        check("--until is inclusive", ids(until="2026-11-20") == ["42"])
        check("--since and --until together", ids(since="2026-11-25", until="2026-11-25") == ["77", "88", "?"])
        check("--issue is repeatable", ids(issues=("77", "88")) == ["77", "88"])
        check("run id is 8 hex characters", all(re.fullmatch(r"[0-9a-f]{8}", r["run"]) for r in rep["executions"]))
        outs = {f: render(rep, f) for f in ("text", "markdown", "json")}
        check("secret marker in prompt, project, cwd, branch, description and session id never printed",
              not any(M in o for o in outs.values()))
        check("unpriced model is shown as unpriced and the total flagged partial",
              "unpriced" in outs["text"] and "* partial" in outs["markdown"])
        check("missing --root is usage error 2, a root with no execution says so and exits 0",
              _quiet(main, ["--root", str(root / "nope")]) == 2 and _quiet(main, ["--root", str(root / "empty")]) == 0
              and render(build(root / "empty"), "text") == "no execution found")
    with tempfile.TemporaryDirectory() as tmp2:  # --by-work, in a tree of its own
        P = Path(tmp2) / ("project-" + M)
        tool = lambda cmd, name="Bash": [{"type": "tool_use", "name": name, "id": "t",  # noqa: E731
                                          "input": {"command": cmd + " " + M}}]
        priced = dict(i=10**6)  # 1M input tokens of Opus: $4.00 a message
        put(P / ("w1-" + M + ".jsonl"), [
            user(T("12-05", "10:00:00"), "#9"),
            *asst(T("12-05", "10:00:01"), "k1", "claude-opus-5-5", [text, tool("git push")], **priced),
            *asst(T("12-05", "10:00:02"), "k2", "claude-opus-5-5", [tool("git push"), [
                {"type": "tool_use", "name": "Edit", "id": "e", "input": {"file_path": "/x/" + M}}]], **priced),
            *asst(T("12-05", "10:00:03"), "k3", "claude-opus-5-5", [tool("pytest -q")], **priced),
            *asst(T("12-05", "10:00:04"), "k4", "claude-opus-5-5", [tool("cat file")], **priced),
            *asst(T("12-05", "10:00:05"), "k5", "claude-opus-5-5", **priced),
            *asst(T("12-05", "10:00:05"), "k7", "claude-opus-5-5", [tool("cat > f && git push")], **priced),
            *asst(T("12-05", "10:00:06"), "k6", "claude-mystery-9", [tool("git push")], **priced),
        ])
        sub(P, "w1-" + M, "z", asst(T("12-05", "10:00:07"), "sz", "claude-opus-5-5",
                                    [[{"type": "tool_use", "name": "Edit", "id": "e2", "input": {}}]], **priced))
        plain, wk = build(Path(tmp2)), build(Path(tmp2), work=True)
        got = {a["kind"]: a for a in wk["work"]["kinds"]}
        check("by work: kind from the union of the lines of a message (tool call only in the second line)",
              got.get("operation", {}).get("messages") == 1)
        check("by work: edit wins over operation, write plus push is mixed, pytest is validation, cat is read, no tool is text",
              {k: a["messages"] for k, a in got.items()}
              == dict(operation=1, edit=1, mixed=1, validation=1, read=1, text=1))
        check("by work: subagent messages excluded, unpriced model left out and flagged, shares add up",
              sum(a["messages"] for a in got.values()) == 6 and near(sum(a["cost"] for a in got.values()), 24.0)
              and wk["work"]["partial"] and near(sum(a["share"] for a in got.values()), 100.0)
              and near(got["text"]["cost"], 4.0))
        check("by work: without the flag the output is the same as before, with it only a table is added",
              "work" not in plain and {k: v for k, v in wk.items() if k != "work"} == plain
              and "kind  " not in render(plain, "text") and "cache write cost" in render(wk, "text")
              and "by work is partial" in render(wk, "markdown") and M not in render(wk, "json"))
    if fails:
        print(f"selftest FAILED: {len(fails)} of {checks[0]}: " + "; ".join(fails))
        return 1
    print(f"selftest OK: {checks[0]} checks")
    return 0


def _quiet(fn, argv: list) -> int:
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(argv)


def main(argv: "list | None" = None) -> int:
    ap = argparse.ArgumentParser(description="Cost of each /execute-backlog run, by model.")
    ap.add_argument("--root", default="~/.claude/projects")
    date = lambda s: datetime.strptime(s, "%Y-%m-%d").strftime("%Y-%m-%d")  # noqa: E731
    ap.add_argument("--since", type=date)
    ap.add_argument("--until", type=date)
    ap.add_argument("--issue", action="append", default=[])
    ap.add_argument("--by-work", action="store_true", help="add what the conversation spent by kind of work")
    fmt = ap.add_mutually_exclusive_group()
    fmt.add_argument("--markdown", action="store_true")
    fmt.add_argument("--json", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return int(e.code or 0)
    if a.selftest:
        return selftest()
    root = Path(a.root).expanduser()
    if not root.is_dir():
        print("root does not exist or is not a directory", file=sys.stderr)
        return 2
    issues = tuple(i.lstrip("#") for i in a.issue)
    print(render(build(root, a.since, a.until, issues, a.by_work), "json" if a.json else "markdown" if a.markdown else "text"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
