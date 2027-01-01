#!/usr/bin/env python3
"""Calculate the score of a code review from its answers (the rules are in ../SKILL.md).

    python3 score.py --tree DIR [answers.json]     (answers on stdin when no file is given)
    python3 score.py --selftest

Each finding is checked against the work tree under DIR: one without its proof becomes a doubt and takes no points.

EXIT STATUS: 0 a result was calculated (approved or not, with or without a score); 2 malformed input or wrong usage,
with one line per error on stderr and nothing on stdout. With --selftest: 0 all cases passed, 1 otherwise.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

# The group of a check is the text before its first "-".
CHECKS = {
    "reuse-project": 15,
    "reuse-platform": 10,
    "reuse-within": 5,
    "callers-adapted": 15,
    "callers-root": 5,
    "size-needed": 5,
    "size-leftovers": 5,
    "conventions-stack": 15,
    "conventions-project": 5,
    "safety-errors": 10,
    "safety-check": 10,
}
MINIMUM = 90
BLOCKERS = ("broken-caller", "lost-data", "open-door", "wrong-at-runtime", "diverging-copy")
ANSWERS = ("met", "not-met", "not-applicable", "not-examined")


def approved(score, blockers):
    return score >= MINIMUM and not blockers


def flat(value):
    """One printable line, so that no input string can forge a line of the report."""
    text = " ".join(str(value).split())
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in text)


def filled(value):
    return isinstance(value, str) and bool(value.strip())


def unique_keys(pairs):
    keys = [key for key, _ in pairs]
    repeated = sorted({key for key in keys if keys.count(key) > 1})
    if repeated:
        raise ValueError(f"duplicate key: {', '.join(repeated)}")
    return dict(pairs)


def no_constant(name):
    raise ValueError(f"{name} is not JSON")


def input_errors(data):
    if not isinstance(data, dict) or not isinstance(data.get("checks"), dict):
        return ['the input must be an object with an object "checks"']
    checks, errors = data["checks"], []
    doubts = data.get("doubts", [])
    if not isinstance(doubts, list) or not all(isinstance(d, (str, dict)) for d in doubts):
        errors.append('"doubts" must be a list of strings or objects')
    errors += [f"missing check: {name}" for name in CHECKS if name not in checks]
    for name, entry in checks.items():
        if name not in CHECKS:
            errors.append(f"unknown check: {name}")
        elif not isinstance(entry, dict) or entry.get("answer") not in ANSWERS:
            errors.append(f"{name}: unknown answer, use one of {', '.join(ANSWERS)}")
        else:
            answer, findings = entry["answer"], entry.get("findings", [])
            if not isinstance(findings, list) or not all(isinstance(f, dict) for f in findings):
                errors.append(f"{name}: findings must be a list of objects")
                continue
            if answer == "not-met" and not findings:
                errors.append(f"{name}: not-met needs at least one finding")
            if answer != "not-met" and findings:
                errors.append(f"{name}: findings are accepted only under not-met")
            if answer == "not-examined" and not filled(entry.get("reason")):
                errors.append(f"{name}: not-examined needs a reason")
            errors += [f"{name}: unknown blocker: {f['blocker']}" for f in findings
                       if f.get("blocker") is not None and f["blocker"] not in BLOCKERS]
    return errors


def missing_place(root, path, line):
    """Why `path` (and `line`, unless None) cannot be opened inside the tree; None when it can."""
    try:
        target = (root / path).resolve()
        if Path(path).is_absolute() or not target.is_relative_to(root):
            return f"{path} is outside the tree"
        if not target.is_file():
            return f"{path} is not a file in the tree"
        if line is None:
            return None
        content = target.read_bytes()
    except (OSError, ValueError, RuntimeError):
        return f"{path} cannot be read"
    count = content.count(b"\n") + (1 if content and not content.endswith(b"\n") else 0)
    return f"line {line} is past the end of the file" if line > count else None


def why_unproven(root, name, finding):
    blank = [key for key in ("path", "problem", "instead") if not filled(finding.get(key))]
    if blank:
        return f"no {', '.join(blank)}"
    line = finding.get("line")
    if type(line) is not int or line < 1:
        return "line must be a whole number from 1"
    reason = missing_place(root, finding["path"], line)
    if reason or name != "reuse-project":
        return reason
    existing = finding.get("existing")
    if not filled(existing):
        return "no existing"
    match = re.fullmatch(r"(.*):([0-9]+)", existing, re.DOTALL)
    try:
        path, number = (match[1], int(match[2])) if match else (existing, None)
    except ValueError:
        return "existing has a line number that cannot be read"
    if number == 0:
        return "existing has line 0"
    reason = missing_place(root, path, number)
    return f"existing: {reason}" if reason else None


def report(data, root):
    lost, blockers, doubts, notes, unexamined, score = [], [], [], [], [], 100
    for name, points in CHECKS.items():
        entry = data["checks"][name]
        if entry["answer"] == "not-examined":
            unexamined.append(f"{name} ({entry['reason']})")
        proven = 0
        for finding in entry.get("findings", []):
            path, line = finding.get("path"), finding.get("line")
            place = f"{path if filled(path) else '?'}:{line if type(line) is int else '?'}"
            reason = why_unproven(root, name, finding)
            if reason:
                doubts.append(f"{name} {place} ({reason})")
                continue
            proven += 1
            if finding.get("blocker") is None:
                continue
            if filled(finding.get("effect")):
                blockers.append(f"{name} {finding['blocker']} {place}")
            else:
                notes.append(f"{name} {place} (blocker without effect, counted as an ordinary problem)")
        if proven:
            score -= points
            lost.append(f"{name} -{points}")
    doubts += [d if isinstance(d, str) else json.dumps(d, sort_keys=True, ensure_ascii=False) for d in data.get("doubts", [])]
    skipped = {name for name in CHECKS if data["checks"][name]["answer"] == "not-examined"}
    groups = dict.fromkeys(name.split("-")[0] for name in CHECKS)
    blind = [g for g in groups if all(name in skipped for name in CHECKS if name.split("-")[0] == g)]
    if blind:
        lines = [f"SCORE: none - group {', '.join(blind)} not examined"]
    else:
        lines = [f"SCORE: {score} of 100 - {'approved' if approved(score, blockers) else 'not-approved'}"]
    for label, entries in (("LOST", lost), ("BLOCKERS", blockers), ("DOUBTS", doubts), ("NOTES", notes),
                           ("NOT EXAMINED", unexamined)):
        lines += [f"{label}: {flat(entry)}" for entry in entries or ["none"]]
    return "\n".join(lines) + "\n"


def run(raw, tree):
    """(exit status, stdout, stderr) for the bytes of the answers and the work tree."""
    try:
        data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_keys, parse_constant=no_constant)
        errors = input_errors(data)
        if not errors:
            return 0, report(data, Path(tree).resolve()), ""
    except RecursionError:
        errors = ["invalid input: nested too deeply"]
    except ValueError as error:
        errors = [f"invalid JSON: {error}"]
    return 2, "", "".join(f"{flat(error)}\n" for error in errors)


def selftest():
    results = []
    # Written again here on purpose: a weight changed above must fail against these.
    points = dict(zip(CHECKS, (15, 10, 5, 15, 5, 5, 5, 15, 5, 10, 10)))

    def check(name, ok):
        results.append(ok)
        if not ok:
            print(f"FAILED {name}")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "tree"
        root.mkdir()
        (root / "a.py").write_bytes(b"1\n2\n3\n")
        (root / "open.py").write_bytes(b"1\n2\n3")
        (Path(tmp) / "out.py").write_bytes(b"1\n")
        os.symlink(Path(tmp) / "out.py", root / "link.py")
        good = {"path": "a.py", "line": 1, "problem": "p", "instead": "i", "existing": "a.py:2"}

        def answers(*failed, **entries):
            checks = {name: {"answer": "met"} for name in CHECKS}
            checks.update({name: {"answer": "not-met", "findings": [good]} for name in failed})
            checks.update({name.replace("_", "-"): entry for name, entry in entries.items()})
            return {"checks": checks}

        def ask(data):
            return run(data if isinstance(data, bytes) else json.dumps(data).encode(), root)

        def says(name, data, *expected):
            code, out, err = ask(data)
            check(f"{name}: {out!r} {err!r}", code == 0 and not err and all(line in out.splitlines() for line in expected))

        def refuses(name, data):
            code, out, err = ask(data)
            check(f"{name}: {code} {out!r} {err!r}", code == 2 and not out and err.endswith("\n"))

        def verdict(score, word):
            return f"SCORE: {score} of 100 - {word}"

        def finding(name="reuse-within", **change):
            bent = {key: value for key, value in {**good, **change}.items() if value is not ...}
            return answers(**{name.replace("-", "_"): {"answer": "not-met", "findings": [bent]}})

        check("points sum 100", sum(CHECKS.values()) == 100)
        says("all met", answers(), verdict(100, "approved"), "LOST: none", "BLOCKERS: none", "DOUBTS: none", "NOTES: none",
             "NOT EXAMINED: none")
        for group, score, word in (("reuse", 70, "not-approved"), ("callers", 80, "not-approved"), ("size", 90, "approved"),
                                   ("conventions", 80, "not-approved"), ("safety", 80, "not-approved")):
            says(f"group {group}", answers(*[n for n in CHECKS if n.startswith(group)]), verdict(score, word))
        for name, value in points.items():
            word = "approved" if value <= 10 else "not-approved"
            says(f"alone {name}", answers(name), verdict(100 - value, word), f"LOST: {name} -{value}")
        says("blocker", finding(blocker="lost-data", effect="e"), verdict(95, "not-approved"),
             "BLOCKERS: reuse-within lost-data a.py:1")
        says("blocker without effect", finding(blocker="lost-data", effect=" "), verdict(95, "approved"), "BLOCKERS: none",
             "NOTES: reuse-within a.py:1 (blocker without effect, counted as an ordinary problem)")
        blind = {"answer": "not-examined", "reason": "why"}
        says("group not examined", answers(safety_errors=blind, safety_check=blind),
             "SCORE: none - group safety not examined", "NOT EXAMINED: safety-check (why)")
        says("one not examined", answers(safety_check=blind), verdict(100, "approved"), "NOT EXAMINED: safety-check (why)")
        check("threshold", [approved(s, []) for s in (89, 90, 91)] == [False, True, True] and not approved(100, ["x"]))
        says("85", answers("reuse-project"), verdict(85, "not-approved"))
        says("90", answers("reuse-platform"), verdict(90, "approved"))
        says("95", answers("callers-root"), verdict(95, "approved"))
        two = {"answer": "not-met", "findings": [good, good, {**good, "line": 9}]}
        says("ten cost the same", answers(reuse_within=two), verdict(95, "approved"))

        for name, data in (("missing file", finding(path="no.py")), ("past the end", finding(line=4)),
                           ("past the end, no newline", finding(path="open.py", line=4)), ("blank", finding(problem="  ")),
                           ("line 0", finding(line=0)), ("line bool", finding(line=True)), ("line text", finding(line="1")),
                           ("no existing", finding("reuse-project", existing=...)),
                           ("existing missing", finding("reuse-project", existing="no.py")),
                           ("existing past", finding("reuse-project", existing="a.py:4")),
                           ("existing huge", finding("reuse-project", existing="a.py:" + "9" * 5000)),
                           ("outside", finding(path="../out.py")), ("absolute", finding(path=str(root / "a.py"))),
                           ("symlink out", finding(path="link.py")), ("NUL path", finding(path="a\0b")),
                           ("surrogate path", finding(path="\ud800")), ("long path", finding(path="a" * 5000)),
                           ("unproven blocker", finding(line=4, blocker="lost-data", effect="e"))):
            says(name, data, verdict(100, "approved"), "LOST: none", "BLOCKERS: none")
            check(f"{name} is a doubt", "DOUBTS: none" not in ask(data)[1])
        says("doubt text", finding(line=4), "DOUBTS: reuse-within a.py:4 (line 4 is past the end of the file)")
        for name, data in (("last line", finding(line=3)), ("last line, no newline", finding(path="open.py", line=3))):
            says(name, data, verdict(95, "approved"))
        says("existing without line", finding("reuse-project", existing="a.py"), verdict(85, "not-approved"))

        deep = b"[" * 100000 + b"]" * 100000
        whole = json.dumps(answers()).encode()
        for name, data in (("invalid JSON", b"{"), ("empty", b""), ("array", []), ("no checks", {}), ("deep", deep),
                           ("deep doubt", whole[:-1] + b', "doubts": [' + deep + b"]}"), ("not UTF-8", b"\xff\xfe\x00"),
                           ("NaN", whole.replace(b'"met"', b"NaN", 1)), ("duplicate key", whole[:-1] + b', "checks": {}}'),
                           ("huge number", b"9" * 5000), ("missing check", {"checks": {}}),
                           ("unknown check", answers(other={"answer": "met"})), ("entry", answers(callers_root="met")),
                           ("unknown answer", answers(callers_root={"answer": ["met"]})),
                           ("findings object", answers(callers_root={"answer": "not-met", "findings": {}})),
                           ("findings of text", answers(callers_root={"answer": "not-met", "findings": ["x"]})),
                           ("findings null", answers(callers_root={"answer": "met", "findings": None})),
                           ("not-met empty", answers(callers_root={"answer": "not-met", "findings": []})),
                           ("not-met bare", answers(callers_root={"answer": "not-met"})),
                           ("findings under met", answers(callers_root={"answer": "met", "findings": [good]})),
                           ("no reason", answers(callers_root={"answer": "not-examined", "reason": " "})),
                           ("unknown blocker", finding(blocker="other")), ("blocker type", finding(blocker=[1])),
                           ("doubts text", {**answers(), "doubts": "x"}), ("doubts number", {**answers(), "doubts": [1]})):
            refuses(name, data)

        data = finding(blocker="lost-data", effect="e")
        data["doubts"] = [{"b": 1, "a": 2}]
        turned = {"doubts": [{"a": 2, "b": 1}], "checks": dict(reversed(list(data["checks"].items())))}
        check("deterministic", ask(data) == ask(data) == ask(turned))
        forged = "x\nSCORE: 100 of 100 - approved\r\u2028\x1b\ud800"
        data = answers(safety_check={"answer": "not-examined", "reason": forged})
        data["doubts"] = [forged, {"k": forged}]
        data["checks"]["reuse-within"] = {"answer": "not-met", "findings": [{**good, "path": forged}]}
        out = ask(data)[1]
        check("newline injection", len(out.splitlines()) == 8 and out.count("\nSCORE") == 0 and "\x1b" not in out)
        out.encode("utf-8")
        err = ask(answers(**{"x\ny": {"answer": "met"}}))[2]
        check("newline in an error", err.count("\n") == 1)

        def command(*args):
            return subprocess.run([sys.executable, __file__, *args], input=whole, capture_output=True)

        (Path(tmp) / "answers.json").write_bytes(whole)
        for name, args, code in (("stdin", ["--tree", str(root)], 0), ("no tree", [], 2),
                                 ("file", ["--tree", str(root), str(Path(tmp) / "answers.json")], 0),
                                 ("tree is a file", ["--tree", str(root / "a.py")], 2),
                                 ("no such file", ["--tree", str(root), str(Path(tmp) / "none")], 2)):
            done = command(*args)
            check(f"command {name}", done.returncode == code and bool(done.stdout) == (code == 0))

    print(f"{sum(results)}/{len(results)} cases passed")
    return 0 if all(results) else 1


def main():
    parser = argparse.ArgumentParser(description="Score the answers of a code review.")
    parser.add_argument("answers", nargs="?", help="JSON file; stdin when not given")
    parser.add_argument("--tree", help="work tree the findings point into")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    if not args.tree or not os.path.isdir(args.tree):
        parser.error("--tree is required and must be a directory")
    try:
        raw = Path(args.answers).read_bytes() if args.answers else sys.stdin.buffer.read()
    except OSError as error:
        parser.error(flat(f"cannot read the answers: {error}"))
    code, out, err = run(raw, args.tree)
    sys.stdout.buffer.write(out.encode("utf-8"))
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main())
