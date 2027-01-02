#!/usr/bin/env python3
"""Decide whether a change may be sent with its quality score, and write the line that says so (#476).

    python3 quality-gate.py --score "<first line of the reviewer>" --serious N --attacks N
                            --reviews N --corrected N --left N [--seconds N] [--accepted]
    python3 quality-gate.py --none "<reason>" [--accepted]
    python3 quality-gate.py --selftest

Run it from the repository whose change is sent: the minimum is `quality.minimum_score` of its backlog config, else 90.

OUTPUT: the line of the score; a second line starting with `NOTE: ` when the minimum could not be taken as written.
EXIT STATUS: 0 the change may be sent with this line; 1 it may not (the line says `not passed`); 2 wrong input, one line on
stderr and nothing on stdout. With --selftest: 0 all cases passed, 1 otherwise.

`line_problem(text)` is the check of that line for the hook that imports this file, so the form has one home.
It checks the form and that the line agrees with itself, never that it is true.
"""

import argparse
import importlib.util
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MOVER_PATH = Path(__file__).with_name("move-card.py")
MINIMUM = 90
ACCEPTED, NOT_PASSED = "accepted by the person", "not passed"
STATES = ("passed", ACCEPTED, NOT_PASSED)
FREE_REASONS = ("no code in the change", "turned off by the person")
ASKED_REASONS = ("reviewer not available", "reviewer failed", "above the ceiling")  # sent only when the person accepts
SAYS_NOT_PASSED = "it says not passed"

NAMES = r"[a-z-]+(?:, [a-z-]+)*"
LIMITS = rf"(?: \((?P<limits>(?:not examined: {NAMES}(?:; in part: {NAMES})?|in part: {NAMES}))\))?"
NUMBER = r"[0-9]{1,6}"  # bounded, so that no input reaches the integer conversion limit
LINE = re.compile(
    rf"Quality: (?:(?P<score>{NUMBER}) of 100|none, group (?P<groups>{NAMES}) not examined), minimum (?P<minimum>{NUMBER}), "
    rf"(?P<serious>{NUMBER}) serious, (?P<state>{'|'.join(STATES)}), (?P<reviews>{NUMBER}) reviews, "
    rf"(?P<corrected>{NUMBER}) corrected, (?P<left>{NUMBER}) left(?:, {NUMBER} s)?{LIMITS}")
REVIEWER = re.compile(
    rf"SCORE: (?:(?P<score>{NUMBER}) of 100 - (?P<word>approved|not-approved){LIMITS}"
    rf"|none - (?P<proven>not-approved, serious problem proven; )?group (?P<groups>{NAMES}) not examined)")
DECORATION = re.compile(r"^(?:[ \t>*_`\\]|[-+] |[0-9]{1,3}[.)] )*")


def flat(text):
    """One printable line."""
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in " ".join(text.split()))


def error_in(line):
    """Why this bare line may not be sent, or None. `not passed` is judged last: any other reason is a broken line."""
    if line.startswith("Quality: none, ") and not line.startswith("Quality: none, group "):
        rest = line.removeprefix("Quality: none, ")
        if rest in FREE_REASONS or rest in [f"{reason}, {ACCEPTED}" for reason in ASKED_REASONS]:
            return None
        if rest in [f"{reason}, {NOT_PASSED}" for reason in ASKED_REASONS]:
            return SAYS_NOT_PASSED
        return "its reason for no score is not a known one, or lacks the person's answer"
    found = LINE.fullmatch(line)
    if not found or (found["groups"] and found["limits"]):
        return "it does not have the form of the line"
    score = None if found["score"] is None else int(found["score"])
    minimum, serious, left = int(found["minimum"]), int(found["serious"]), int(found["left"])
    if minimum > 100 or (score or 0) > 100:
        return "a score and a minimum go from 0 to 100"
    if int(found["reviews"]) < 1:
        return "a score needs at least 1 review"
    if left < serious:
        return "fewer problems left than serious ones"
    if score is not None and score < 100 and not left:
        return "a score below 100 leaves at least 1 problem"
    if found["state"] == "passed" and (score is None or score < minimum or serious):
        return "passed needs a score of at least the minimum and 0 serious"
    return SAYS_NOT_PASSED if found["state"] == NOT_PASSED else None


def line_problem(text: str) -> "str | None":
    """None when some line of `text` is a valid line that may be sent; else one short sentence saying why not."""
    first = None
    for raw in text.splitlines():
        line = DECORATION.sub("", raw).rstrip(" \t*_`\\")
        if not line.startswith("Quality:"):
            continue
        reason = error_in(line)
        if reason is None:
            return None
        first = first or f'"{flat(line[:160])}": {reason}'
    return first or 'there is no "Quality:" line'


def clone_of(root):
    """The clone of a linked work tree, beside which the workspace config is; any other repository gives itself."""
    if (root / ".git").is_file() and not (root / ".github/backlog.yml").is_file():
        git = root / (root / ".git").read_text(encoding="utf-8").partition("gitdir:")[2].strip()
        if git.parent.name == "worktrees":
            return git.parents[2]
    return root


def minimum_of(start):
    """(minimum, note or None) from the backlog config that applies to `start`."""
    try:
        spec = importlib.util.spec_from_file_location("move_card", MOVER_PATH)
        mover = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        spec.loader.exec_module(mover)
    except Exception as error:
        return MINIMUM, f"move-card.py could not be loaded ({type(error).__name__}), so {MINIMUM} is used"
    try:
        root = mover.repo_root(start)
        config = mover.load_config(clone_of(root) if root else start)
    except (mover.BoardError, OSError, ValueError, RuntimeError) as error:
        return MINIMUM, f"{flat(str(error))}, so {MINIMUM} is used"
    if "quality" not in config:
        return MINIMUM, None
    quality = config["quality"]
    if not isinstance(quality, dict):
        wrong = f"quality is not a map: {repr(quality)[:60]}"
    elif "minimum_score" not in quality:
        wrong = "quality has no minimum_score"
    else:
        value = quality["minimum_score"]
        if type(value) is int and 0 <= value <= 100:
            return value, None
        wrong = f"quality.minimum_score is {repr(value)[:60]}, not a whole number from 0 to 100"
    return MINIMUM, f"{wrong}, so {MINIMUM} is used"


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError(message)


def count(text):
    if not re.fullmatch(NUMBER, text):
        raise argparse.ArgumentTypeError("not a whole number from 0")
    return int(text)


def arguments(argv):
    parser = Parser(description="Write the line of the quality score.", allow_abbrev=False)
    parser.add_argument("--score", help="first line of the reviewer")
    parser.add_argument("--none", help="why there is no score")
    for name in ("serious", "attacks", "reviews", "corrected", "left", "seconds"):
        parser.add_argument(f"--{name}", type=count)
    parser.add_argument("--accepted", action="store_true", help="the person chose to accept it")
    parser.add_argument("--selftest", action="store_true")
    return parser.parse_args(argv)


def without_score(args):
    given = [name for name in ("score", "serious", "attacks", "reviews", "corrected", "left", "seconds")
             if getattr(args, name) is not None]
    if given:
        raise ValueError(f"--none does not go with --{', --'.join(given)}")
    if args.none in FREE_REASONS:
        return f"Quality: none, {args.none}"
    if args.none in ASKED_REASONS:
        return f"Quality: none, {args.none}, {ACCEPTED if args.accepted else NOT_PASSED}"
    raise ValueError(f"unknown reason for --none, use one of: {'; '.join(FREE_REASONS + ASKED_REASONS)}")


def with_score(args, start):
    """(line, note or None)."""
    missing = [name for name in ("score", "serious", "attacks", "reviews", "corrected", "left") if getattr(args, name) is None]
    if missing:
        raise ValueError(f"missing --{', --'.join(missing)} (or use --none)")
    first = args.score.strip()
    found = REVIEWER.fullmatch(first)
    if not found:
        if first.startswith("SCORE: none - "):
            raise ValueError('this reviewer line has no score, use --none "reviewer failed"')
        raise ValueError("--score is not the first line of the reviewer, as score.py prints it")
    score = None if found["score"] is None else int(found["score"])
    if found["word"] == "approved" and args.serious:
        raise ValueError("the reviewer says approved, which does not agree with --serious above 0: "
                         "a confirmed doubt or an open attack goes in --attacks")
    if found["word"] == "not-approved" and score >= MINIMUM and not args.serious:
        raise ValueError(f"not-approved with {MINIMUM} or more means a serious problem, and --serious is 0")
    if found["proven"] and not args.serious:
        raise ValueError("the reviewer says a serious problem is proven, and --serious is 0")
    minimum, note = minimum_of(start)
    serious = args.serious + args.attacks
    passed = score is not None and score >= minimum and not serious
    state = "passed" if passed else ACCEPTED if args.accepted else NOT_PASSED
    head = f"none, group {found['groups']} not examined" if score is None else f"{score} of 100"
    line = (f"Quality: {head}, minimum {minimum}, {serious} serious, {state}, {args.reviews} reviews, "
            f"{args.corrected} corrected, {args.left} left")
    if args.seconds is not None:
        line += f", {args.seconds} s"
    if score is not None and found["limits"]:
        line += f" ({found['limits']})"
    return line, note


def run(argv, start):
    """(exit status, stdout, stderr)."""
    try:
        args = arguments(argv)
        line, note = (without_score(args), None) if args.none is not None else with_score(args, start)
        reason = error_in(line)
        if reason not in (None, SAYS_NOT_PASSED):
            raise ValueError(reason)
    except ValueError as error:
        return 2, "", f"quality-gate: {flat(str(error))[:400]}\n"
    return (1 if reason else 0), f"{line}\n" + (f"NOTE: {note}\n" if note else ""), ""


def selftest():
    global MOVER_PATH
    results = []

    def check(name, ok):
        results.append(ok)
        if not ok:
            print(f"FAILED {name}")

    base = "repo: acme/app\nproject:\n  owner: acme\n  number: 1\n"
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp).resolve() / "app"
        (repo / ".git").mkdir(parents=True)
        (repo / ".github").mkdir()
        config = repo / ".github/backlog.yml"

        def configure(extra):
            config.write_text(base + extra, encoding="utf-8")

        def ask(score, *more, serious=0, attacks=0, left=1, reviews=1, corrected=0):
            return run(["--score", score, "--serious", str(serious), "--attacks", str(attacks), "--reviews", str(reviews),
                        "--corrected", str(corrected), "--left", str(left), *more], repo)

        def gives(name, got, code, line, note=None):
            status, out, err = got
            lines = out.splitlines()
            noted = len(lines) == 1 if note is None else len(lines) == 2 and lines[1].startswith("NOTE: ") and note in lines[1]
            check(f"{name}: {got}", status == code and lines[:1] == [line] and noted and not err)

        def refuses(name, got, says=""):
            status, out, err = got
            check(f"{name}: {got}", status == 2 and not out and err.count("\n") == 1 and err.endswith("\n") and says in err)

        def scored(score, minimum=90, serious=0, state="passed", left=1):
            return (f"Quality: {score} of 100, minimum {minimum}, {serious} serious, {state}, 1 reviews, 0 corrected, "
                    f"{left} left")

        ok95 = "SCORE: 95 of 100 - approved"
        configure("")
        gives("89", ask("SCORE: 89 of 100 - not-approved"), 1, scored(89, state="not passed"))
        gives("90", ask("SCORE: 90 of 100 - approved"), 0, scored(90))
        gives("91", ask("SCORE: 91 of 100 - approved"), 0, scored(91))
        gives("serious with a high score", ask("SCORE: 95 of 100 - not-approved", serious=1), 1,
              scored(95, serious=1, state="not passed"))
        gives("open attack with a high score", ask(ok95, attacks=1), 1, scored(95, serious=1, state="not passed"))
        gives("accepted", ask("SCORE: 80 of 100 - not-approved", "--accepted"), 0, scored(80, state="accepted by the person"))
        gives("accepted on a change that passes", ask(ok95, "--accepted"), 0, scored(95))
        gives("time and parenthesis",
              ask("SCORE: 95 of 100 - approved (not examined: safety-check; in part: callers-adapted)", "--seconds", "86"), 0,
              "Quality: 95 of 100, minimum 90, 0 serious, passed, 1 reviews, 0 corrected, 1 left, 86 s "
              "(not examined: safety-check; in part: callers-adapted)")
        blind = "SCORE: none - group safety not examined"
        gives("group blind", ask(blind, "--accepted", serious=1, left=2, reviews=2, corrected=1), 0,
              "Quality: none, group safety not examined, minimum 90, 1 serious, accepted by the person, 2 reviews, "
              "1 corrected, 2 left")
        gives("groups blind, proven",
              ask("SCORE: none - not-approved, serious problem proven; group callers, safety not examined", serious=1), 1,
              "Quality: none, group callers, safety not examined, minimum 90, 1 serious, not passed, 1 reviews, "
              "0 corrected, 1 left")

        for value, minimum in (("0", 0), ("100", 100)):
            configure(f"quality:\n  minimum_score: {value}\n")
            passed = 95 >= minimum
            state = "passed" if passed else "not passed"
            gives(f"minimum {value}", ask(ok95), 0 if passed else 1, scored(95, minimum, state=state))
        for name, extra, says in (
                ("101", "quality:\n  minimum_score: 101\n", "101"), ("-1", "quality:\n  minimum_score: -1\n", "'-1'"),
                ("90.5", "quality:\n  minimum_score: 90.5\n", "'90.5'"), ("text", "quality:\n  minimum_score: high\n", "'high'"),
                ("quoted", 'quality:\n  minimum_score: "80"\n', "'80'"), ("empty", "quality:\n  minimum_score:\n", "None"),
                ("not a map", "quality: 80\n", "not a map"), ("empty map", "quality:\n", "not a map"),
                ("no minimum_score", "quality:\n  other: 1\n", "no minimum_score"),
                ("broken", "- broken\n", "could not be read")):
            configure(extra)
            gives(f"minimum {name}", ask(ok95), 0, scored(95), note=says)
        config.unlink()
        gives("no config", ask(ok95), 0, scored(95), note="no backlog config")
        linked = Path(tmp).resolve() / "elsewhere/linked"
        linked.mkdir(parents=True)
        (linked / ".git").write_text(f"gitdir: {repo}/.git/worktrees/linked\n", encoding="utf-8")
        workspace = repo.parent / "backlog.yml"
        workspace.write_text(base + "quality:\n  minimum_score: 97\n", encoding="utf-8")
        check("the workspace minimum from a linked work tree", minimum_of(linked) == (97, None) == minimum_of(repo))
        workspace.unlink()
        mover, MOVER_PATH = MOVER_PATH, repo / "no-such.py"
        gives("no move-card.py", ask(ok95), 0, scored(95), note="move-card.py")
        MOVER_PATH = mover

        configure("quality:\n  minimum_score: 95\n")
        gives("approved below the minimum", ask("SCORE: 92 of 100 - approved"), 1, scored(92, 95, state="not passed"))
        configure("quality:\n  minimum_score: 80\n")
        gives("not-approved above the minimum", ask("SCORE: 85 of 100 - not-approved"), 0, scored(85, 80))

        for reason in ("no code in the change", "turned off by the person"):
            for more in ([], ["--accepted"]):
                gives(f"none {reason} {more}", run(["--none", reason, *more], repo), 0, f"Quality: none, {reason}")
        for reason in ("reviewer not available", "reviewer failed", "above the ceiling"):
            gives(f"none {reason}", run(["--none", reason], repo), 1, f"Quality: none, {reason}, not passed")
            gives(f"none {reason} accepted", run(["--none", reason, "--accepted"], repo), 0,
                  f"Quality: none, {reason}, accepted by the person")
        refuses("unknown reason", run(["--none", "no time"], repo), "reviewer not available")
        refuses("none with a count", run(["--none", "reviewer failed", "--left", "1"], repo), "--left")
        refuses("score without counts", run(["--score", ok95], repo), "--serious")
        refuses("nothing", run([], repo))
        refuses("approved and serious", ask(ok95, serious=1), "goes in --attacks")
        refuses("no count of attacks", run(["--score", ok95, "--serious", "0", "--reviews", "1", "--corrected", "0", "--left", "1"],
                                           repo), "missing --attacks")
        refuses("not-approved at 90 with no serious", ask("SCORE: 90 of 100 - not-approved"))
        refuses("proven with no serious", ask("SCORE: none - not-approved, serious problem proven; group size not examined"))
        refuses("left below serious", ask("SCORE: 95 of 100 - not-approved", attacks=1, serious=1, left=1))
        refuses("no problem left below 100", ask(ok95, left=0))
        refuses("no review", ask(ok95, reviews=0))
        refuses("score above 100", ask("SCORE: 101 of 100 - approved"))
        refuses("negative", ask(ok95, serious=-1))
        refuses("huge", ask(ok95, left="9" * 5000))
        refuses("another none", ask("SCORE: none - something else"), '--none "reviewer failed"')
        refuses("not the line", ask("looks good"))
        refuses("unknown argument", ask(ok95, "--more\nlines"))

        for line in ("Quality: 95 of 100, minimum 90, 0 serious, passed, 1 reviews, 0 corrected, 1 left, 86 s "
                     "(not examined: safety-check; in part: callers-adapted)",
                     "Quality: none, group safety not examined, minimum 90, 1 serious, accepted by the person, 2 reviews, "
                     "1 corrected, 2 left",
                     "Quality: none, no code in the change",
                     "Quality: none, reviewer failed, accepted by the person",
                     "text\n- **Quality: none, no code in the change**\nmore", "> `Quality: none, no code in the change`",
                     "\\`Quality: none, no code in the change\\`",
                     "Quality: fine\n1. Quality: none, turned off by the person"):
            check(f"valid {line!r}", line_problem(line) is None)
        for name, text, says in (
                ("not passed", "Quality: none, reviewer failed, not passed", "not passed"),
                ("below its minimum", scored(89), "at least the minimum"),
                ("passed with serious", scored(95, serious=1), "0 serious"),
                ("minimum 101", scored(95, 101, state="accepted by the person"), "0 to 100"),
                ("group passed", "Quality: none, group size not examined, minimum 0, 0 serious, passed, 1 reviews, 0 corrected, "
                 "0 left", "passed needs"),
                ("none unaccepted", "Quality: none, reviewer failed", "reason"), ("fine", "Quality: fine", '"Quality: fine"'),
                ("no line", "all good", 'no "Quality:" line'),
                ("in a sentence", "the Quality: none, no code in the change", "no "),
                ("other digits", scored("\u0669\u0665"), "form"), ("huge number", scored("9" * 5000), "form"),
                ("huge text", "Quality: " + "a" * 1_000_000, "form")):
            got = line_problem(text)
            check(f"{name}: {str(got)[:300]}", got is not None and says in got and len(got) < 300)

        def command(*args):
            done = subprocess.run([sys.executable, __file__, *args], cwd=repo, capture_output=True, text=True)
            return done.returncode, done.stdout, done.stderr

        configure("")
        gives("command with a score", command("--score", ok95, "--serious", "0", "--attacks", "0", "--reviews", "1",
                                              "--corrected", "0", "--left", "1"), 0, scored(95))
        refuses("command with wrong input", command("--none", "no time"), "unknown reason")

    print(f"{sum(results)}/{len(results)} cases passed")
    return 0 if all(results) else 1


def main():
    if "--selftest" in sys.argv[1:]:
        return selftest()
    code, out, err = run(sys.argv[1:], Path.cwd())
    sys.stdout.write(out)
    sys.stderr.write(err)
    return code


if __name__ == "__main__":
    sys.exit(main())
