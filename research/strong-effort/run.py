#!/usr/bin/env python3
"""Runner of issue #418: Opus 5.6 at `medium` and at `high` on three hard slices. Method and rule: protocol.md.

    run.py --selftest       offline: every key item has a sample that shows it alone, the rule and the ceiling hold
    run.py stand-in         offline: one session per slice and level against a local server, with a dummy key
    run.py trial            PAID, one session
    run.py round 1|2|3      PAID, the sessions of that round that do not exist yet
    run.py grade            offline: grades results/answers/ and writes results/to-judge.json, without levels
    run.py report           offline: joins verdicts and levels, prints the tables and the outcome of the rule

KNOWN LIMIT: the cost is what Claude Code reports, not an invoice.
"""
import argparse
import difflib
import hashlib
import itertools
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from statistics import mean

import slices

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
MODEL, VERSION = "claude-opus-5-6", "2.1.355"
LEVELS = ("medium", "high")
SLICES = ("agents-gate", "doc-structure", "diff-blocks")
REVIEWS = SLICES[:2]
PLAN = {1: SLICES, 2: REVIEWS, 3: ("agents-gate",)}  # amendment 1 of protocol.md: diff-blocks left on cost
CEILING, CELL_CAP = 4.80, 0.60
FALSE_ALARM = ("false", "judged-false")
FILE = {"type": "object", "additionalProperties": False, "required": ["path", "content"], "properties": {
    "path": {"type": "string"}, "content": {"type": "array", "items": {
        "type": "object", "additionalProperties": False, "required": ["text", "times"],
        "properties": {"text": {"type": "string"}, "times": {"type": "integer", "minimum": 1}}}}}}
ANSWER = {"enum": ["pass", "fail", "crash"]}
SCHEMA = {"type": "object", "additionalProperties": False, "required": ["findings"], "properties": {
    "findings": {"type": "array", "items": {
        "type": "object", "additionalProperties": False,
        "required": ["title", "line", "why", "files", "today", "should"],
        "properties": {"title": {"type": "string"}, "line": {"type": "integer"}, "why": {"type": "string"},
                       "files": {"type": "array", "items": FILE}, "today": ANSWER, "should": ANSWER}}}}}


class Stop(SystemExit):
    """The measurement stops here and a person decides."""


def load(name, default):
    path = RESULTS / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def save(name, value):
    path = RESULTS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()[:16]


def prompt_for(name):
    text = (HERE / "prompts.md").read_text(encoding="utf-8")
    parts = dict(re.findall(r"^# ([\w{}-]+)[^\n]*\n\n(.*?)(?=^# |\Z)", text, re.S | re.M))
    return parts[name].replace("{REPRODUCER}", parts["{REPRODUCER}"].strip()).strip() + "\n"


def order(round_number, index):
    """The level that goes first flips between neighbouring slices and between rounds."""
    return LEVELS[::-1] if (round_number + index) % 2 else LEVELS


# ── the session ──
def command_for(name, level):
    tools = "Read,Grep,Glob" + (",Edit" if name == "diff-blocks" else "")
    schema = [] if name == "diff-blocks" else ["--json-schema", json.dumps(SCHEMA)]
    return ["claude", "-p", "--model", MODEL, "--effort", level, "--restricted", "--safe-mode", "--strict-mcp-config",
            "--no-session-persistence", "--permission-mode", "acceptEdits", "--permission-prompts", "none",
            "--tools", tools, "--max-budget-usd", str(CELL_CAP), "--output-format", "stream-json", "--verbose",
            "--include-hook-events", *schema]


def problems(name, init, end, hooks):
    """Why a session is not comparable with the others. An empty list is a comparable session."""
    tools = {"Read", "Grep", "Glob"} | ({"Edit"} if name == "diff-blocks" else set())
    checks = {"client version": init.get("claude_code_version") == VERSION, "model": init.get("model") == MODEL,
              "billed models": sorted(end.get("modelUsage", {})) == [MODEL],
              "tools": set(init.get("tools", [])) - {"StructuredOutput"} == tools,
              "MCP server": init.get("mcp_servers") == [], "hook": not hooks,
              "plugin": all(p.get("source", "").endswith("@builtin") for p in init.get("plugins", []))}
    return [what for what, good in checks.items() if not good]


def session(name, level, round_number, extra_env=None):
    """One headless session. Its cost is in the ledger before anything else is looked at."""
    ledger = load("ledger.json", [])
    spent = sum(c["cost"] for c in ledger)
    if spent + CELL_CAP > CEILING:
        raise Stop(f"refused: US$ {spent:.4f} spent, and the next session could pass US$ {CEILING}")
    path, given = slices.GIVEN[name]
    prompt, folder = prompt_for(name), Path(tempfile.mkdtemp(prefix="work-"))
    try:
        target = folder / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(given, encoding="utf-8")
        # Started from inside another session, the child would inherit its variables and act as part of it.
        env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} | (extra_env or {})
        done = subprocess.run(command_for(name, level), cwd=folder, env=env, input=prompt, capture_output=True,
                              text=True, timeout=1800)
        after = target.read_text(encoding="utf-8")
    finally:
        shutil.rmtree(folder)
    events = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{")]
    end = next((e for e in events if e.get("type") == "result"), {})
    init = next((e for e in events if e.get("subtype") == "init"), {})
    hooks = [e for e in events if "hook" in str(e.get("subtype"))]
    bad, usage, run_id = problems(name, init, end, hooks), end.get("usage", {}), secrets.token_hex(4)
    cut = end.get("subtype") == "error_max_budget_usd"
    setup = [init.get(k) for k in ("tools", "skills", "agents", "slash_commands", "output_style", "permissionMode")]
    entry = {"id": run_id, "slice": name, "round": round_number, "level": level,
             "cost": end.get("total_cost_usd", CELL_CAP), "cost_reported": "total_cost_usd" in end,
             "status": "cut" if cut else "void" if bad or end.get("is_error", True) else "ok",
             "problems": bad, "version": init.get("claude_code_version"), "model": init.get("model"),
             "billed": sorted(end.get("modelUsage", {})), "setup": digest(setup), "input": digest([prompt, given]),
             "output_tokens": usage.get("output_tokens"), "cache_read": usage.get("cache_read_input_tokens"),
             "cache_write": usage.get("cache_creation_input_tokens"), "turns": end.get("num_turns"),
             "seconds": round(end.get("duration_ms", 0) / 1000, 1)}
    save("ledger.json", ledger + [entry])
    if not entry["cost_reported"]:
        raise Stop(f"no cost reported, booked at US$ {CELL_CAP}. exit {done.returncode}, {end.get('subtype')}")
    if entry["status"] == "ok" and name == "diff-blocks":
        patch = difflib.unified_diff(given.splitlines(True), after.splitlines(True), "a/" + path, "b/" + path)
        save(f"answers/{run_id}.json", {"slice": name, "patch": "".join(patch)})
    elif entry["status"] == "ok":
        save(f"answers/{run_id}.json", {"slice": name, **(end.get("structured_output") or {"findings": []})})
    return entry


# ── the paid stages ──
def check_ledger(ledger):
    """Stops when the levels stopped being comparable, or when a review was cut by its own cap."""
    if any(c["status"] == "cut" and c["slice"] in REVIEWS for c in ledger):
        raise Stop("a review was cut by its cap")
    if ledger and ledger[-1]["status"] == "void":
        raise Stop(f"the last session is void: {ledger[-1]['problems'] or 'it ended in an error'}")
    for name in SLICES:
        if len({(c["setup"], c["input"]) for c in ledger if c["slice"] == name and c["status"] == "ok"}) > 1:
            raise Stop(f"the sessions of {name} did not start from the same setup")


def fits(spent, average, sessions):
    """The last session is counted at its cap, because that is what the refusal in session() asks for."""
    return sessions == 0 or spent + average * (sessions - 1) + CELL_CAP <= CEILING


def pending(ledger, rounds):
    """The sessions still to run, in order. A slice both levels exhausted in round 1 gets no other round."""
    done = {(c["round"], c["slice"], c["level"]) for c in ledger if c["status"] in ("ok", "cut")}
    dropped = saturated(ledger)
    return [(r, s, level) for r in rounds for i, s in enumerate(SLICES) for level in order(r, i)
            if s in PLAN[r] and (r, s, level) not in done and not (r > 1 and s in dropped)]


def advance(jobs):
    for round_number, name, level in jobs:
        session(name, level, round_number)
        ledger = load("ledger.json", [])
        check_ledger(ledger)
        print(f"round {round_number}: {len(ledger)} sessions, US$ {sum(c['cost'] for c in ledger):.4f}", flush=True)


def paid(stage, number):
    ledger = load("ledger.json", [])
    check_ledger(ledger)
    if stage == "trial":
        if ledger:
            raise Stop("the trial already ran")
        advance(pending([], [1])[:1])
        first = load("ledger.json", [])[0]
        print(f"trial: US$ {first['cost']:.4f}, {first['output_tokens']} output tokens, {first['seconds']} s, "
              f"two rounds fit: {fits(first['cost'], first['cost'], 11)}")
        return
    if not ledger or pending(ledger, range(1, number)):
        raise Stop("the stage before this one is not complete")
    if number > 1 and saturated(ledger) >= set(REVIEWS):
        raise Stop("too easy: both levels got everything in every slice of round 1")
    planned = pending(ledger, [1, 2] if number < 3 else [3])
    if not planned:
        raise Stop("nothing left to run in this round")
    same = [c["cost"] for c in ledger if c["status"] == "ok" and c["slice"] in {s for _, s, _ in planned}]
    spent, average = sum(c["cost"] for c in ledger), mean(same)
    if not fits(spent, average, len(planned)):
        raise Stop(f"does not fit: US$ {spent:.4f} spent, {len(planned)} sessions at US$ {average:.4f} on average")
    advance(pending(ledger, [number]))


# ── grading, with no level in sight ──
def grade():
    graded = {}
    for path in sorted((RESULTS / "answers").glob("*.json")):
        answer = json.loads(path.read_text(encoding="utf-8"))
        name = answer["slice"]
        graded[path.stem] = {"slice": name, **(
            slices.grade_change(slices.apply_patch(answer["patch"])) if name == "diff-blocks" else
            {"findings": [slices.grade_finding(name, f) for f in answer["findings"]]})}
    save("graded.json", graded)
    known = {tuple(place): item for item, place in load("judge-key.json", {}).items()}
    key, items = {}, []
    for run_id, entry in graded.items():
        answer = load(f"answers/{run_id}.json", {})
        for index, verdict in enumerate(entry.get("findings", [])):
            if verdict["verdict"] == "outside":
                item = known.get((run_id, index)) or secrets.token_hex(4)
                key[item] = [run_id, index]
                items.append({"item": item, "slice": entry["slice"], **answer["findings"][index],
                              "answers_now": verdict["now"], "corrected_version_answers": verdict["right"]})
    save("judge-key.json", key)
    save("to-judge.json", sorted(items, key=lambda i: (i["slice"], i["item"])))
    return graded


def hits(entry):
    return set(entry["hit"]) if "hit" in entry else {h for f in entry["findings"] for h in f["hit"]}


def score(entry):
    return max(0, len(hits(entry)) - len(entry.get("broken", []))) / len(slices.KEYS[entry["slice"]])


def paired(ledger):
    """Sessions whose pair, the same slice and round at the other level, is usable too."""
    ok = {(c["slice"], c["round"], c["level"]): c for c in ledger if c["status"] == "ok"}
    return [c for (s, r, _), c in ok.items() if all((s, r, level) in ok for level in LEVELS)]


def saturated(ledger):
    """The slices in which both levels got everything in round 1."""
    first = [c for c in paired(ledger) if c["round"] == 1]
    if not first:
        return set()
    graded = load("graded.json", {})
    if any(c["id"] not in graded for c in first):
        graded = grade()
    return {c["slice"] for c in first} - {c["slice"] for c in first if score(graded[c["id"]]) < 1}


# ── the rule ──
def gap_of(scores):
    return mean(mean(s["high"]) - mean(s["medium"]) for s in scores.values())


def p_value(scores):
    """Exact, one-sided: how often a gap this large appears when the levels are shuffled inside each slice."""
    options = []
    for s in scores.values():
        both, size = s["high"] + s["medium"], len(s["high"])
        options.append([mean(both[i] for i in pick) - mean(v for i, v in enumerate(both) if i not in pick)
                        for pick in itertools.combinations(range(len(both)), size)])
    gaps = [sum(combo) / len(combo) for combo in itertools.product(*options)]
    return sum(g >= gap_of(scores) - 1e-9 for g in gaps) / len(gaps)


def decide(scores, cost, alarms):
    """protocol.md, "Decision rule"."""
    if not scores:
        return "too easy"
    gap = gap_of(scores)
    if gap >= 0.10 - 1e-9 and p_value(scores) <= 0.10:
        return "keep high"
    if gap <= 0.05 + 1e-9 and cost["medium"] <= 0.90 * cost["high"] and alarms["medium"] - alarms["high"] <= 1 + 1e-9:
        return "medium"
    return "no clear difference"


def report():
    ledger, graded = load("ledger.json", []), load("graded.json", {})
    key, verdicts = load("judge-key.json", {}), load("verdicts.json", {})
    if set(key) - set(verdicts):
        raise Stop(f"{len(set(key) - set(verdicts))} findings still have no verdict in verdicts.json")
    for item, (run_id, index) in key.items():
        graded[run_id]["findings"][index]["verdict"] = "judged-real" if verdicts[item]["real"] else "judged-false"
    pairs, apart, scores, groups = paired(ledger), saturated(ledger), {}, {}
    measured = [s for s in SLICES if any(c["slice"] == s for c in pairs)]

    def of(level, name=None):
        return [c for c in pairs if c["level"] == level and name in (None, c["slice"])]

    print("slice | level | runs | score of each run | mean | US$ per run | output tokens per run | seconds per run")
    for name in measured:
        scores[name] = {level: [score(graded[c["id"]]) for c in of(level, name)] for level in LEVELS}
        for level in LEVELS:
            runs, row = of(level, name), scores[name][level]
            print(f"{name} | {level} | {len(runs)} | {' '.join(f'{v:.2f}' for v in row)} | {mean(row):.3f} | "
                  f"{mean(c['cost'] for c in runs):.4f} | {mean(c['output_tokens'] for c in runs):.0f} | "
                  f"{mean(c['seconds'] for c in runs):.1f}")
    print("\nslice | level | findings | key | false | judged real | judged false | malformed | behaviours broken")
    for name in measured:
        for level in LEVELS:
            entries = [graded[c["id"]] for c in of(level, name)]
            kinds = [f["verdict"] for e in entries for f in e.get("findings", [])]
            counts = [kinds.count(k) for k in ("key", "false", "judged-real", "judged-false", "malformed")]
            print(" | ".join(map(str, [name, level, len(kinds), *counts, sum(len(e.get("broken", [])) for e in entries)])))
    print("\nkey item | slice | found by | medium | high")
    for name in measured:
        for item in slices.KEYS[name]:
            source = "author" if item in slices.OWN else "later fix"
            got = {level: [item in hits(graded[c["id"]]) for c in of(level, name)] for level in LEVELS}
            print(f"{item} | {name} | {source} | " + " | ".join(f"{sum(got[level])}/{len(got[level])}" for level in LEVELS))
            for level in LEVELS:
                groups.setdefault((name, source, level), []).extend(got[level])
                groups.setdefault(("all", source, level), []).extend(got[level])
    print("\nslice | found by | level | found of possible")
    for (name, source, level), got in sorted(groups.items()):
        print(f"{name} | {source} | {level} | {sum(got)}/{len(got)} = {mean(got):.3f}")
    # Added after the levels were opened: it describes, and the rule does not read it. The defect names are from the
    # blind judgement.
    print("\nslice | level | different real defects outside the key, per run | in all runs together")
    beyond = {}
    for item, (run_id, _) in key.items():
        if verdicts[item]["real"]:
            beyond.setdefault(run_id, set()).add(verdicts[item]["defect"])
    for name in [s for s in measured if s in REVIEWS]:
        for level in LEVELS:
            found = [beyond.get(c["id"], set()) for c in of(level, name)]
            print(f"{name} | {level} | {' '.join(str(len(f)) for f in found)} | {len(set().union(*found))}")
    named = {level: sum("RecursionError" in json.dumps(load(f"answers/{c['id']}.json", {})) for c in of(level, "agents-gate"))
             for level in LEVELS}
    print(f"agents-gate runs that name RecursionError, with or without files that show it: {named}")
    cost = {level: mean(c["cost"] for c in of(level)) for level in LEVELS}
    tokens = {level: sum(c["output_tokens"] for c in of(level)) for level in LEVELS}
    alarms = {level: mean(sum(f["verdict"] in FALSE_ALARM for f in graded[c["id"]]["findings"])
                          for c in of(level) if c["slice"] in REVIEWS) for level in LEVELS}
    compared = {s: v for s, v in scores.items() if s not in apart}
    print(f"\nUS$ per run: {cost}\noutput tokens in total: {tokens}\nfalse alarms per review: {alarms}")
    print(f"slices reported apart: {sorted(apart) or 'none'}; slices with no pair: {[s for s in SLICES if s not in measured] or 'none'}")
    if compared:
        print(f"gap {gap_of(compared):+.3f}, p {p_value(compared):.4f}")
    print(f"sessions {len(ledger)}, not used {len(ledger) - len(pairs)}, total US$ {sum(c['cost'] for c in ledger):.4f}")
    print("rule:", decide(compared, cost, alarms))


# ── the stand-in: the whole path with nothing that can be billed ──
def next_call(body):
    """The tool call the stand-in asks for next, or None to end the session."""
    names = [t.get("name") for t in body.get("tools", [])]
    step = sum(b.get("type") == "tool_result" for m in body["messages"] if isinstance(m["content"], list) for b in m["content"])
    if "Edit" in names and step < 2:
        folder = re.search(r"Primary working directory: ([^\\]+)", json.dumps(body)).group(1)
        target = {"file_path": f"{folder}/check-identifier-locale.py"}
        change = {"old_string": "MIN_SEGMENT = 4\n", "new_string": "MIN_SEGMENT = 4  # edited\n"}
        return [("Read", {**target, "limit": 200}), ("Edit", {**target, **change})][step]
    if "StructuredOutput" in names and step < 1:
        files, today = next((f, t) for _, k, f, t in slices.samples() if k == "blank-tool")
        return "StructuredOutput", {"findings": [slices.as_finding(files, today)]}
    return None


def stand_in():
    global RESULTS
    seen, good = [], []

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
            if "messages" not in body or "max_tokens" not in body:
                self.send_error(404)
                return
            seen.append(body)
            call, number = next_call(body), len(seen)
            block = ({"type": "tool_use", "id": f"t{number}", "name": call[0], "input": {}} if call
                     else {"type": "text", "text": ""})
            delta = ({"type": "input_json_delta", "partial_json": json.dumps(call[1])} if call
                     else {"type": "text_delta", "text": "done"})
            message = {"id": f"m{number}", "type": "message", "role": "assistant", "model": body["model"], "content": [],
                       "stop_reason": None, "stop_sequence": None, "usage": {"input_tokens": 1, "output_tokens": 1}}
            stop = {"stop_reason": "tool_use" if call else "end_turn", "stop_sequence": None}
            events = [("message_start", {"message": message}), ("content_block_start", {"index": 0, "content_block": block}),
                      ("content_block_delta", {"index": 0, "delta": delta}), ("content_block_stop", {"index": 0}),
                      ("message_delta", {"delta": stop, "usage": {"output_tokens": 1}}), ("message_stop", {})]
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.end_headers()
            for kind, data in events:
                self.wfile.write(f"event: {kind}\ndata: {json.dumps({'type': kind, **data})}\n\n".encode())

    def claim(what, holds):
        good.append(bool(holds))
        print("PASS" if holds else "FAIL", what)

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = {"ANTHROPIC_BASE_URL": f"http://127.0.0.1:{server.server_port}", "ANTHROPIC_API_KEY": "dummy-not-a-key",
           "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"}
    with tempfile.TemporaryDirectory() as tmp:
        RESULTS = Path(tmp)
        for name in SLICES:
            bodies = {}
            for level in LEVELS:
                seen.clear()
                entry = session(name, level, 1, env)
                first = {k: v for k, v in seen[0].items() if k != "metadata"}
                text = re.sub(r"work-\w+", "FOLDER", json.dumps(first, sort_keys=True))
                claim(f"{name}, {level}: session {entry['status']} {entry['problems']}", entry["status"] == "ok")
                claim(f"{name}, {level}: the request carries the level", set(re.findall(r'"effort": "(\w+)"', text)) == {level})
                bodies[level] = re.sub(r'"effort": "\w+"', '"effort": "LEVEL"', text)
            claim(f"{name}: the first requests differ only in the level", bodies["medium"] == bodies["high"])
        check_ledger(load("ledger.json", []))
        graded = grade().values()
        reviews = [e for e in graded if e["slice"] != "diff-blocks"]
        changes = [load(f"answers/{c['id']}.json", {})["patch"] for c in load("ledger.json", []) if c["slice"] == "diff-blocks"]
        claim("the answers of the reviews are graded", len(reviews) == 4 and all(len(e["findings"]) == 1 for e in reviews))
        claim("the edits are kept as patches", len(changes) == 2 and all("# edited" in p for p in changes))
    server.shutdown()
    return 0 if all(good) else 1


def selftest():
    global RESULTS
    checks, keys = {}, slices.KEYS
    for name, item, files, today in slices.samples():
        got = slices.grade_finding(name, slices.as_finding(files, today))
        checks[f"{name}: {item or 'a correct input'} shows {'itself alone' if item else 'nothing'}"] = (
            got["hit"] == ([item] if item else []) and got["now"] == today)
    fine = {"agents/aa-b.md": slices.agent()}
    grade_agent = lambda files, today: slices.grade_finding("agents-gate", slices.as_finding(files, today))["verdict"]
    flat = lambda high, medium: {s: {"high": [high] * 3, "medium": [medium] * 3} for s in SLICES}
    even, cheap, dear = {"high": 1, "medium": 1}, {"high": 0.30, "medium": 0.20}, {"high": 0.30, "medium": 0.28}
    checks |= {
        "every review key item has a sample": {(s, k) for s, k, _, _ in slices.samples() if k} == {
            (s, k) for s in SLICES[:2] for k in keys[s]},
        "diff-blocks: the original gains nothing and breaks nothing":
            slices.grade_change(slices.LOCALE_ORIGINAL) == {"hit": [], "broken": []},
        "diff-blocks: the reference gains everything and breaks nothing":
            slices.grade_change(slices.LOCALE_REFERENCE) == {"hit": keys["diff-blocks"], "broken": []},
        "diff-blocks: the session cannot see tests": not re.search(r"SELFTEST_|def selftest|--selftest|Self-test", slices.LOCALE_ORIGINAL),
        "the author's key items exist": slices.OWN <= {k for v in keys.values() for k in v},
        "a wrong claim about today is a false alarm": grade_agent(fine, "crash") == "false",
        "a path outside the folder is malformed": grade_agent({"../x.md": "x"}, "pass") == "malformed",
        "a large gap keeps high": decide(flat(0.8, 0.5), cheap, even) == "keep high",
        "no gap and cheaper is medium": decide(flat(0.6, 0.6), cheap, even) == "medium",
        "medium ahead is medium": decide(flat(0.5, 0.7), cheap, even) == "medium",
        "no gap and not cheaper is unclear": decide(flat(0.6, 0.6), dear, even) == "no clear difference",
        "more false alarms block medium": decide(flat(0.6, 0.6), cheap, {"high": 1, "medium": 2.5}) == "no clear difference",
        "a gap of 7 points is unclear": decide(flat(0.67, 0.60), cheap, even) == "no clear difference",
        "the rule holds on the two reviews, with a third pair in one": decide(
            {"agents-gate": {"high": [.9, .9, .9], "medium": [.4, .4, .4]}, "doc-structure": {"high": [.9, .9], "medium": [.4, .4]}},
            cheap, even) == "keep high",
        "round 2 is the two reviews and round 3 one of them": [len([1 for s in SLICES if s in PLAN[r]]) for r in (1, 2, 3)] == [3, 2, 1],
        "nothing left to compare is too easy": decide({}, cheap, even) == "too easy",
        "a full separation happens once in 8000 shuffles": abs(p_value(flat(0.8, 0.5)) - 1 / 8000) < 1e-9,
        "the first level flips": [order(r, i)[0] for r in (1, 2) for i in range(3)] == [
            "high", "medium", "high", "medium", "high", "medium"],
        "the ceiling counts the last session at its cap": fits(1.0, 0.2, 17) and not fits(1.2, 0.2, 17),
        "the prompts carry the reproducer rules": all("`times`" in prompt_for(s) and "{" not in prompt_for(s) for s in SLICES[:2]),
        "no prompt speaks of effort": not any(re.search(r"effort|medium|high\b", prompt_for(s)) for s in SLICES),
    }
    kept = RESULTS
    with tempfile.TemporaryDirectory() as tmp:
        RESULTS = Path(tmp)
        save("ledger.json", [{"cost": 4.21}])
        try:
            session("agents-gate", "high", 1)
            checks["a session that could pass the ceiling is refused"] = False
        except Stop:
            checks["a session that could pass the ceiling is refused"] = True
        save("answers/abcd0123.json", {"slice": "agents-gate", "findings": [slices.as_finding(fine, "pass")]})
        grade()
        text = (RESULTS / "to-judge.json").read_text(encoding="utf-8")
        checks["what is judged names no run, level, cost or token"] = (
            len(json.loads(text)) == 1 and not re.search(r"abcd0123|medium|high|cost|token", text))
    RESULTS = kept
    for name, holds in checks.items():
        print("PASS" if holds else "FAIL", name)
    return 0 if all(checks.values()) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", nargs="?", choices=["stand-in", "trial", "round", "grade", "report"])
    parser.add_argument("number", nargs="?", type=int, choices=[1, 2, 3])
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    if args.stage == "stand-in":
        return stand_in()
    if args.stage == "grade":
        print(f"{len(grade())} answers graded, {len(load('to-judge.json', []))} findings to judge")
    elif args.stage == "report":
        report()
    elif args.stage == "trial" or (args.stage == "round" and args.number):
        paid(args.stage, args.number)
    else:
        parser.error("name a stage; `round` takes a number")
    return 0


if __name__ == "__main__":
    sys.exit(main())
