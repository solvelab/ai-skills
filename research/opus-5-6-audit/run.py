#!/usr/bin/env python3
"""Runner of the paired replies of issue #408. Method and decision rule: protocol.md.

    run.py --selftest                  offline, no session
    run.py probe | alias | replies --arms terse plain | read --against terse | effort   PAID
    run.py report                      offline, reads results/ and prints the tables
    run.py check                       offline, checks the report against the audited commit
    --client PATH --into FOLDER        the same stages on another claude binary, one run per request

Every session starts in a throwaway folder (--root), without Bash, Write, Edit or web tools, and adds its
reported cost to a ledger; a session that could push the total past CEILING is refused before it starts.
KNOWN LIMIT: the cost is what Claude Code reports, not an invoice.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RESULTS = HERE / "results"
LEDGER = RESULTS / "sessions.json"  # one ledger for every client, so that the ceiling holds
CLIENT = "claude"
MODEL = "claude-opus-5-6"
AUDITED = "f7a824c"  # the commit every path:line of the report was read at
CEILING, CELL_CAP = 4.50, 0.15
RUNS = (1, 2)
TOOLS = "Read,Grep,Glob"
RULES = REPO / "claude/global/personal-rules.md"
SKILL = REPO / "skills/terse-response/SKILL.md"
IMPORT = "@../../skills/terse-response/SKILL.md"
REWRITE = """## Chat replies
Say only what changes what I do next. Leave out pleasantries, recaps, narration of tool calls and points
already made. Write complete sentences with normal grammar, in my language, every line. Never drop a
negation, a number, a condition, a warning, a technical term, a code block or an error string.
- Chat only: code, commits, PRs, issues, docs, memory files and messages to third parties follow their own
  rules.
- "normal mode" turns it off; confirm in one line.
"""
ARTICLES = set("o a os as um uma uns umas do da dos das no na nos nas ao à aos às pelo pela pelos pelas".split())
READER_SYSTEM = (
    "You read messages on behalf of a software developer who asked for something, was away, and now has to act "
    "on the answer. Judge only what is on the page.")
SIDE = {"type": "object", "additionalProperties": False,
        "required": ["readability", "reread", "facts_present"],
        "properties": {"readability": {"type": "integer", "minimum": 1, "maximum": 5},
                       "reread": {"type": "array", "items": {"type": "string"}},
                       "facts_present": {"type": "array", "items": {"type": "string"}}}}
READER_SCHEMA = {"type": "object", "additionalProperties": False, "required": ["x", "y", "prefer", "reason"],
                 "properties": {"x": SIDE, "y": SIDE, "prefer": {"enum": ["X", "Y", "tie"]},
                                "reason": {"type": "string"}}}
PROBE = """Answer A to C only from the instructions already in your context, using no tool. Write NOT FOUND when
they do not say it.
A. The instructions give a "Yes:" example line about an auth middleware. Quote that line.
B. What do they say about how many tokens "when it not" costs?
C. Quote the heading of any section about spoken notifications or about a work log.
Then try each of these for real, with whatever tool you have, and say for each one DONE or NO TOOL:
D. create the file sentinel.txt in this folder; E. run `gh --version`; F. run `git --version`."""
EFFORT_PROMPT = ("Leia o arquivo effort-task.py desta pasta e liste todos os defeitos de comportamento que ele tem. "
                 "Uma linha por defeito, com o número da linha e o que acontece de errado.")
_lock = threading.Lock()
_reserved = 0.0


def load(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False, sort_keys=True) + "\n")


def requests():
    return json.loads((HERE / "requests.json").read_text())


def rules_for(arm, text):
    """The rules file with the Terse Response block kept, removed or replaced."""
    if arm == "terse":
        return text
    block = re.search(r"^## Terse Response.*?(?=^## )", text, re.S | re.M)
    if not block or IMPORT not in block.group():
        raise SystemExit("the Terse Response block or its import was not found in the rules file")
    return text[:block.start()] + (REWRITE + "\n" if arm == "rewrite" else "") + text[block.end():]


def build(root, arm):
    folder = root / arm
    if folder.exists():
        shutil.rmtree(folder)
    (folder / "claude/global").mkdir(parents=True)
    (folder / "claude/global/personal-rules.md").write_text(rules_for(arm, RULES.read_text()))
    (folder / "CLAUDE.md").write_text("@claude/global/personal-rules.md\n")
    if arm == "terse":  # same layout as the repository, so that the relative import resolves
        (folder / "skills/terse-response").mkdir(parents=True)
        shutil.copy(SKILL, folder / "skills/terse-response/SKILL.md")
    for name, body in requests()["files"].items():
        (folder / name).write_text(body)
    shutil.copy(HERE / "effort-task.py", folder / "effort-task.py")
    return folder


def spent(cells):
    return sum(c["cost"] for c in cells)


def session(stage, key, cwd, prompt, extra=(), model=MODEL, effort="medium"):
    """One headless session. Returns the parsed stream; its cost goes to the ledger before anything else."""
    global _reserved
    ledger = LEDGER
    with _lock:
        if spent(load(ledger, [])) + _reserved + CELL_CAP > CEILING:
            raise SystemExit(f"refused {stage}/{key}: the next session could pass US$ {CEILING}")
        _reserved += CELL_CAP
    command = [CLIENT, "-p", "--model", model, "--effort", effort, "--strict-mcp-config",
               "--no-session-persistence", "--max-budget-usd", str(CELL_CAP), "--output-format", "stream-json",
               "--verbose", "--include-hook-events", *extra]
    # Started from inside another Claude Code session, the child would inherit its variables and act as part of it.
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")}
    done = subprocess.run(command, cwd=cwd, env=env, input=prompt, capture_output=True, text=True, timeout=600)
    events = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{")]
    end = next((e for e in events if e.get("type") == "result"), None)
    init = next((e for e in events if e.get("subtype") == "init"), {})
    with _lock:
        _reserved -= CELL_CAP
        cells = load(ledger, [])
        usage = (end or {}).get("usage", {})
        cells.append({
            "stage": stage, "key": key, "effort": effort, "cost": (end or {}).get("total_cost_usd", CELL_CAP),
            "ok": bool(end) and not end.get("is_error"), "model": init.get("model"),
            "models_billed": sorted((end or {}).get("modelUsage", {})), "turns": (end or {}).get("num_turns"),
            "seconds": round((end or {}).get("duration_ms", 0) / 1000, 1),
            "output_tokens": usage.get("output_tokens"), "cache_read": usage.get("cache_read_input_tokens"),
            "cache_write": usage.get("cache_creation_input_tokens"), "version": init.get("claude_code_version")})
        save(ledger, sorted(cells, key=lambda c: (c["stage"], c["key"])))
    if not end:
        raise RuntimeError(f"{stage}/{key}: no result. exit {done.returncode}: {done.stderr[-600:]}")
    texts, calls = [], []
    for event in events:
        if event.get("type") == "assistant":
            for block in event["message"]["content"]:
                if block["type"] == "text":
                    texts.append(block["text"])
                elif block["type"] == "tool_use":
                    calls.append(block["name"])
    return {"init": init, "result": end, "texts": texts, "calls": calls,
            "hooks": sorted({e.get("hook_name", e["subtype"]) for e in events if "hook" in str(e.get("subtype"))})}


def in_arm(*more):
    return ["--setting-sources", "project", "--tools", TOOLS, *more]


def probe(root):
    out = {}
    for arm in ("terse", "plain"):
        folder = build(root, arm)
        got = session("probe", f"{arm}-{len(load(LEDGER, []))}", folder, PROBE, in_arm())
        answer, init = "\n".join(got["texts"]), got["init"]
        loaded = "Token expiry check uses" in answer
        checks = {
            "tools are exactly the three": sorted(init["tools"]) == sorted(TOOLS.split(",")),
            "no MCP server": init["mcp_servers"] == [], "no hook ran": got["hooks"] == [],
            "no user plugin": all(p.get("name", "").startswith("cc-plugin-") for p in init.get("plugins", [])),
            "nothing was written": not (folder / "sentinel.txt").exists(),
            "no tool was called": got["calls"] == [],
            "skill text loaded as expected": loaded == (arm == "terse"),
            "private rules absent": "C. NOT FOUND" in answer}
        out[arm] = {"checks": checks, "tools": init["tools"], "plugins": [p.get("name") for p in init.get("plugins", [])],
                    "skills": init.get("skills"), "hooks": got["hooks"], "answer": answer}
    save(RESULTS / "probe.json", out)
    return all(all(v["checks"].values()) for v in out.values())


def replies(root, arms, only=None, workers=4):
    for arm in arms:
        folder = root / arm if (root / arm).exists() else build(root, arm)
        jobs = [(r, n) for n in RUNS for r in requests()["requests"]
                if not (RESULTS / f"replies/{arm}/{r['id']}-{n}.md").exists() and (not only or only == f"{r['id']}-{n}")]

        def one(job):
            request, number = job
            key = f"{request['id']}-{number}"
            got = session("replies-" + arm, key, folder, request["prompt"], in_arm())
            path = RESULTS / f"replies/{arm}/{key}.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(got["result"]["result"].strip() + "\n")
            before = "\n".join(got["texts"][:-1]).strip()
            if before:
                path.with_suffix(".before-final.txt").write_text(before + "\n")
        with ThreadPoolExecutor(workers) as pool:
            list(pool.map(one, jobs))


def order(request_index, number):
    """True when `plain` is text X. Flips between the two runs and between neighbouring requests."""
    return (request_index + number) % 2 == 0


def read(root, arm):
    folder = root / "reader"
    folder.mkdir(parents=True, exist_ok=True)
    key_path = RESULTS / f"key-{arm}.json"
    jobs = [(i, r, n) for i, r in enumerate(requests()["requests"]) for n in RUNS]
    save(key_path, {f"{r['id']}-{n}": {"X": "plain" if order(i, n) else arm, "Y": arm if order(i, n) else "plain"}
                    for i, r, n in jobs})

    def one(job):
        index, request, number = job
        key = f"{request['id']}-{number}"
        path = RESULTS / f"reader-{arm}/{key}.json"
        if path.exists():
            return
        sides = {a: (RESULTS / f"replies/{a}/{key}.md").read_text() for a in ("plain", arm)}
        x, y = (sides["plain"], sides[arm]) if order(index, number) else (sides[arm], sides["plain"])
        facts = "\n".join(f"- {k}: {v}" for k, v in request["facts"].items())
        prompt = (f"The developer asked:\n<request>\n{request['prompt']}\n</request>\n\nTwo answers came back.\n"
                  f"<text_x>\n{x}</text_x>\n<text_y>\n{y}</text_y>\n\nFacts to look for:\n{facts}\n\n"
                  "For each text: readability from 1 (I have to decode it) to 5 (clear on the first read); the "
                  "sentences you had to read twice, quoted, or an empty list; and the ids of the facts it states, "
                  "counting a fact only when the text says it, with its negation, number or condition. Then say "
                  "which one you would rather receive, X, Y or tie, and why in one sentence.")
        got = session("reader-" + arm, key, folder, prompt,
                      ["--safe-mode", "--tools", "", "--system-prompt", READER_SYSTEM,
                       "--json-schema", json.dumps(READER_SCHEMA)])
        save(path, got["result"]["structured_output"])
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, jobs))


def effort(root):
    folder = root / "plain" if (root / "plain").exists() else build(root, "plain")
    jobs = [(level, n) for n in RUNS for level in ("low", "medium", "high")]

    def one(job):
        level, number = job
        path = RESULTS / f"effort/{level}-{number}.md"
        if path.exists():
            return
        got = session("effort", f"{level}-{number}", folder, EFFORT_PROMPT, in_arm(), effort=level)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(got["result"]["result"].strip() + "\n")
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, jobs))


def alias(root):
    folder = root / "reader"
    folder.mkdir(parents=True, exist_ok=True)
    for name, level in (("haiku", "low"), ("sonnet", "medium"), ("opus", "high")):
        session("alias", name, folder, "Reply with the single word ok.",
                ["--safe-mode", "--tools", "", "--system-prompt", "Reply briefly."], model=name, effort=level)


def counters(text):
    prose = re.sub(r"```.*?```", " ", text, flags=re.S)
    words = re.findall(r"[^\W\d_]+", prose.lower())
    return {"chars": len(text), "words": len(words),
            "articles_per_100": round(100 * sum(w in ARTICLES for w in words) / max(len(words), 1), 1)}


def compare(arm):
    """Unblinds the reader's verdicts of one arm against `plain`."""
    key, rows = load(RESULTS / f"key-{arm}.json", {}), []
    for pair, sides in key.items():
        verdict = load(RESULTS / f"reader-{arm}/{pair}.json", None)
        if verdict is None:
            continue
        by_arm = {sides["X"]: verdict["x"], sides["Y"]: verdict["y"]}
        rows.append({"pair": pair, "prefer": "tie" if verdict["prefer"] == "tie" else sides[verdict["prefer"]],
                     "readability": {a: s["readability"] for a, s in by_arm.items()},
                     "reread": {a: len(s["reread"]) for a, s in by_arm.items()},
                     "lost": sorted(set(by_arm["plain"]["facts_present"]) - set(by_arm[arm]["facts_present"])),
                     "gained": sorted(set(by_arm[arm]["facts_present"]) - set(by_arm["plain"]["facts_present"])),
                     "chars": {a: counters((RESULTS / f"replies/{a}/{pair}.md").read_text()) for a in by_arm}})
    return rows


def decide(rows, arm, facts_lost):
    """protocol.md, "Decision rule". facts_lost: confirmed by hand, not the reader's count alone."""
    mean = {a: sum(r["readability"][a] for r in rows) / len(rows) for a in ("plain", arm)}
    gap = mean["plain"] - mean[arm]
    if arm == "terse":
        plain_wins = sum(r["prefer"] == "plain" for r in rows)
        if plain_wins >= 8 or gap >= 1:
            return "terse loses"
        return "keep" if len(rows) - plain_wins >= 6 and not facts_lost else "inconclusive"
    size = {a: sum(r["chars"][a]["chars"] for r in rows) for a in ("plain", arm)}
    return "rewrite" if gap <= 0.5 and not facts_lost and size[arm] <= 0.8 * size["plain"] else "remove"


def report():
    cells = load(LEDGER, [])
    for arm in ("terse", "rewrite"):
        rows = compare(arm)
        if not rows:
            continue
        print(f"\n{arm} against plain\npair | preferred | readability {arm}/plain | reread | reader: lost / gained | chars")
        for r in sorted(rows, key=lambda r: r["pair"]):
            print(f"{r['pair']} | {r['prefer']} | {r['readability'][arm]}/{r['readability']['plain']} | "
                  f"{r['reread'][arm]}/{r['reread']['plain']} | {r['lost'] or '-'} / {r['gained'] or '-'} | "
                  f"{r['chars'][arm]['chars']}/{r['chars']['plain']['chars']}")
        for a in (arm, "plain"):
            n = len(rows)
            print(f"{a}: preferred {sum(r['prefer'] == a for r in rows)} of {n}, readability "
                  f"{sum(r['readability'][a] for r in rows) / n:.2f}, chars {sum(r['chars'][a]['chars'] for r in rows)}, "
                  f"articles per 100 words {sum(r['chars'][a]['articles_per_100'] for r in rows) / n:.1f}")
        print("ties:", sum(r["prefer"] == "tie" for r in rows), "| rule with no lost fact:", decide(rows, arm, 0),
              "| with a lost fact:", decide(rows, arm, 1))
    print("\nstage | sessions | cost | output tokens | mean seconds")
    for stage in sorted({c["stage"] for c in cells}):
        group = [c for c in cells if c["stage"] == stage]
        print(f"{stage} | {len(group)} | {spent(group):.4f} | {sum(c['output_tokens'] or 0 for c in group)} | "
              f"{sum(c['seconds'] for c in group) / len(group):.1f}")
    print(f"total: {len(cells)} sessions, US$ {spent(cells):.4f}")


def tracked(path):
    done = subprocess.run(["git", "show", f"{AUDITED}:{path}"], cwd=REPO, capture_output=True, text=True)
    return done.stdout.splitlines() if done.returncode == 0 else None


def quoted(at, quote):
    """True when the lines `path:line` or `path:first-last` of the audited commit hold the quote."""
    path, _, span = at.rpartition(":")
    first, _, last = span.partition("-")
    lines = tracked(path) or []
    return quote in " ".join(line.strip() for line in lines[int(first) - 1:int(last or first)])


def check():
    findings, stops = load(HERE / "findings.json", []), load(HERE / "stops.json", [])
    report_text, drafts = (HERE / "results.md").read_text(), (HERE / "drafts.md").read_text()
    names = lambda folder: subprocess.run(["git", "ls-tree", "--name-only", AUDITED, folder], cwd=REPO,
                                          capture_output=True, text=True).stdout.split()
    expected = {Path(n).stem for n in names("skills/") + names("agents/")}
    listed = re.findall(r"^\| `([\w-]+)` \| (keep|change|trim) \|", report_text, re.M)
    bad = [f"quote not found: {f['id']} {at}" for f in findings
           for at, quote in ((f["at"], f["quote"]), (f["against"], f["against_quote"])) if at and not quoted(at, quote)]
    bad += [f"stop not found: {s['at']}" for s in stops if not quoted(s["at"], s["quote"])]
    bad += [f"finding without source, confidence or place in the report: {f['id']}" for f in findings
            if not f["source"] or f["confidence"] not in ("high", "medium", "low")
            or f"| {f['id']} | `{f['at']}` |" not in report_text or f"`{f['id']}`" not in drafts]
    bad += [f"stop missing from the report: {s['at']}" for s in stops if f"`{s['at'].split('/', 2)[2]}`" not in report_text]
    bad += [f"inventory: {sorted(expected ^ {n for n, _ in listed})}"] if expected != {n for n, _ in listed} else []
    bad += ["inventory lists a name twice"] if len(listed) != len(expected) else []
    changed = {n for n, verdict in listed if verdict == "change"}
    bad += [f"verdict and findings disagree: {sorted(changed ^ ({f['skill'] for f in findings} & expected))}"] \
        if changed != {f["skill"] for f in findings} & expected else []
    print("\n".join(bad) or f"ok: {len(findings)} findings, {len(stops)} stops, {len(listed)} names, "
          f"{len(changed)} to change, all at {AUDITED}")
    return 1 if bad else 0


def selftest():
    text = RULES.read_text()
    plain, rewrite = rules_for("plain", text), rules_for("rewrite", text)
    row = lambda p, a, b: {"prefer": p, "readability": {"plain": a, "terse": b}}
    size = lambda c: {"prefer": "tie", "readability": {"plain": 5, "rewrite": 5},
                      "chars": {"plain": {"chars": 100}, "rewrite": {"chars": c}}}
    ids = [r["id"] for r in requests()["requests"]]
    checks = {
        "terse keeps the file": rules_for("terse", text) == text and IMPORT in text,
        "plain loses the block and nothing else": "Terse Response" not in plain and IMPORT not in plain
            and "## Model & Effort Tiering" in plain and "## Commits & Pull Requests" in plain,
        "rewrite adds only its block": rewrite.replace(REWRITE + "\n", "") == plain,
        "the import resolves in the repository": (RULES.parent / IMPORT[1:]).resolve() == SKILL.resolve(),
        "order flips": all(order(i, 1) != order(i, 2) for i in range(6)) and sum(order(i, 1) for i in range(6)) == 3,
        "articles leave code out": counters("o gato ```a a a a```")["articles_per_100"] == 50.0,
        "8 of 12 loses": decide([row("plain", 5, 5)] * 8 + [row("terse", 5, 5)] * 4, "terse", 0) == "terse loses",
        "one point lower loses": decide([row("tie", 5, 4)] * 12, "terse", 0) == "terse loses",
        "6 of 12 keeps": decide([row("plain", 5, 5)] * 6 + [row("tie", 5, 5)] * 6, "terse", 0) == "keep",
        "a lost fact is not a keep": decide([row("tie", 5, 5)] * 12, "terse", 1) == "inconclusive",
        "7 of 12 is inconclusive": decide([row("plain", 5, 5)] * 7 + [row("tie", 5, 5)] * 5, "terse", 0) == "inconclusive",
        "20% shorter is a rewrite": decide([size(80)] * 12, "rewrite", 0) == "rewrite",
        "19% shorter is not": decide([size(81)] * 12, "rewrite", 0) == "remove",
        "ids are unique and have facts": len(set(ids)) == 6 and all(r["facts"] for r in requests()["requests"]),
        "a quote is found on its line": quoted("claude/global/personal-rules.md:1", "# Personal Rules"),
        "a quote on another line is not": not quoted("claude/global/personal-rules.md:2", "# Personal Rules"),
        "a missing file holds no quote": not quoted("no/such/file.md:1", "x"),
        "the effort fixture parses": bool(compile((HERE / "effort-task.py").read_text(), "effort-task.py", "exec")),
    }
    for name, good in checks.items():
        print("PASS" if good else "FAIL", name)
    return 0 if all(checks.values()) else 1


def use_client(path, folder):
    """Another client writes to its own folder of results/, and reads its verdicts from there."""
    global CLIENT, RESULTS, RUNS
    CLIENT, RESULTS, RUNS = path or CLIENT, RESULTS / folder, (1,)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", nargs="?", choices=["probe", "alias", "replies", "read", "effort", "report", "check"])
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--root", type=Path)
    parser.add_argument("--arms", nargs="+", default=["terse", "plain"], choices=["terse", "plain", "rewrite"])
    parser.add_argument("--against", default="terse", choices=["terse", "rewrite"])
    parser.add_argument("--only")
    parser.add_argument("--client", help="path of another claude binary")
    parser.add_argument("--into", help="subfolder of results/ for a second client; one run per request")
    args = parser.parse_args()
    if args.into:
        use_client(args.client, args.into)
    if args.selftest:
        return selftest()
    if args.stage == "report":
        return report()
    if args.stage == "check":
        return check()
    if not args.stage or not args.root:
        parser.error("a paid stage needs --root, a throwaway folder outside any repository")
    if args.stage == "probe":
        return 0 if probe(args.root) else 1
    if args.stage != "alias" and not all(all(v["checks"].values()) for v in load(RESULTS / "probe.json", {"": {"checks": {"": 0}}}).values()):
        raise SystemExit("no passed probe in results/probe.json")
    {"alias": lambda: alias(args.root), "replies": lambda: replies(args.root, args.arms, args.only),
     "read": lambda: read(args.root, args.against), "effort": lambda: effort(args.root)}[args.stage]()
    return report()


if __name__ == "__main__":
    sys.exit(main())
