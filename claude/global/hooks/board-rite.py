#!/usr/bin/env python3
"""PreToolUse hook (Bash) — the Project card reaches Ready before the issue's branch exists.

The `execute-backlog` skill walks a card Backlog -> Ready -> In progress -> In review and names the
branch of issue <n> `backlog/<n>-<slug>`. The order was written in the skill and still skipped: on
2026-12-12, 2096 of 2626 worked cards across 8 boards had no Ready event (issue #270). Creating that
branch is the one act of the execution that carries the issue number, so it is where the order is
measured:

    card before Ready                  the command is DENIED; the reason names the issue, the column,
                                       the command that moves the card and the waiver
    card in Ready or any later column  silent
    closed issue                       silent
    number held in a shell variable    the command runs, with the same message: the number is not known yet
    card that could not be read        the command runs, and a message says the column was not verified
    any other command                  silent, no network call, no import

The card is read by `read_card` in skills/execute-backlog/references/move-card.py, found relative to
this file; when that file is missing the hook is silent.

WAIVER: `BOARD_RITE_MODE=inform`, exported for the session or prefixed to one command. The hook then
informs instead of denying. Any other value is the default mode, so a typo opens nothing.

WHAT IS RECOGNISED: `git switch -c|-C|--create|--force-create`, `git checkout -b|-B` and
`git worktree add -b|-B`, behind `rtk`, `env`, `command` or `VAR=value`, with `git -C <dir>` and an
earlier `cd <dir>` in the same command deciding which repository's config answers.

WHAT THIS HOOK DOES NOT COVER
    - A branch with another name, `backlog/<slug>` without a number included, or one created by `git branch`, `gh issue develop`, a script, an
      alias or a variable that expands to git. A command the shell lexer cannot read is let through.
    - How long the card stayed in Ready: moving it there and on to In progress in a row passes. The
      skill asks for Ready before the plan; this hook cannot see the plan.
    - In a multi-repo workspace the branch of a secondary repository carries the primary issue's
      number. Without `workspace.issues_repo` the number is resolved against the repository the branch
      is created in, so it can meet an unrelated open issue; the reason names title and URL for that.
    - Only sessions that wired it. It persists nothing, and credentials stay inside `gh`.

Wiring (~/.claude/settings.json) — the timeout sits above the lookup's own 7 s:

    "hooks": {
      "PreToolUse": [
        {"matcher": "Bash",
         "hooks": [{"type": "command",
                    "command": "python3 ~/ai-skills/claude/global/hooks/board-rite.py",
                    "timeout": 15}]}
      ]
    }

Modes: (default) read one payload from stdin   |   --selftest assert the decisions without network.
"""

import importlib.util
import json
import os
import re
import shlex
import sys
from pathlib import Path

# hooks -> global -> claude -> repository root
MOVER_PATH = Path(__file__).resolve().parents[3] / "skills/execute-backlog/references/move-card.py"
MODE_ENV = "BOARD_RITE_MODE"
MODE_INFORM = "inform"
EVENT = "PreToolUse"

BRANCH = re.compile(r"backlog/(?:(\d+)(?:-|$)|[$`])")     # no group: the number is known only to the shell
ASSIGNMENT = re.compile(r"[A-Za-z_]\w*=")
HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)(\w+)\1(.*?)\n[\s\S]*?^[ \t]*\2[ \t]*$", re.MULTILINE)
OPERATORS = ";&|()<>\n"
WRAPPERS = {"rtk", "proxy", "env", "command", "time", "!", "{", "if", "then", "do", "else"}
CREATE_FLAGS = {"switch": {"-c", "-C", "--create", "--force-create"},
                "checkout": {"-b", "-B"}, "worktree": {"-b", "-B"}}


def load_mover():
    """Import the shipped script by path; its name has a hyphen. None when it is missing or broken."""
    try:
        spec = importlib.util.spec_from_file_location("move_card", MOVER_PATH)
        module = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        spec.loader.exec_module(module)
        return module
    except Exception:
        return None


def simple_commands(command: str) -> "list[list[str]]":
    """The command split at shell operators and newlines, quotes honoured, heredoc bodies dropped."""
    command = HEREDOC.sub(lambda m: m[3] + "\n", command).replace("\\\n", " ")
    lexer = shlex.shlex(command, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    parts = [[]]
    try:
        for token in lexer:
            if token and not token.strip(OPERATORS):
                parts.append([])
            else:
                parts[-1].append(token)
    except ValueError:
        return []
    return [part for part in parts if part]


def created_branches(command: str, cwd: str) -> "list[tuple[str, Path, bool]]":
    """(issue number, directory, waived) for each `backlog/<n>-*` branch the command creates."""
    found, here = [], Path(cwd)
    for words in simple_commands(command):
        waived = False
        while words and (words[0] in WRAPPERS or ASSIGNMENT.match(words[0])):
            waived = waived or words[0] == f"{MODE_ENV}={MODE_INFORM}"
            words = words[1:]
        if len(words) > 1 and words[0] == "cd":
            here = here / os.path.expanduser(words[1])
        if not words or os.path.basename(words[0]) != "git":
            continue
        where, rest = here, words[1:]
        while rest and rest[0].startswith("-"):
            if rest[0] == "-C" and len(rest) > 1:
                where = where / os.path.expanduser(rest[1])
            rest = rest[2:] if rest[0] in ("-C", "-c") else rest[1:]
        if not rest or rest[0] not in CREATE_FLAGS or (rest[0] == "worktree" and rest[1:2] != ["add"]):
            continue
        flags = CREATE_FLAGS[rest[0]]
        for at, word in enumerate(rest[1:], 1):
            flag, joined, name = word.partition("=")
            if flag in flags:
                branch = BRANCH.match(name if joined else "".join(rest[at + 1:at + 2]))
                if branch:
                    found.append((branch[1] or "", where, waived))
    return found


def evaluate(payload: dict, mover, mode: "str | None" = None) -> "dict | None":
    """The whole decision, isolated from stdin and stdout so the selftest can drive it."""
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if payload.get("tool_name") != "Bash" or not isinstance(command, str) or "backlog/" not in command:
        return None
    cwd = payload.get("cwd")
    branches = created_branches(command, cwd if isinstance(cwd, str) and cwd else os.getcwd())
    if not branches:
        return None
    mover = mover()
    if mover is None:
        return None
    mode = mode if mode is not None else os.environ.get(MODE_ENV, "").strip().lower()
    notes = []
    for number, where, waived in branches:
        if not number:
            notes.append("BOARD-RITE: column not verified: the branch takes its issue number from a shell "
                         "variable. The card passes through Ready and In progress before the branch exists.")
            continue
        try:
            if not where.is_dir():         # `cd $dir`, or a clone this same command makes
                raise mover.BoardError(f"cannot tell the repository from '{where}'")
            card = mover.read_card(number, where)
        except Exception as error:         # a lookup that fails must never cost the command
            notes.append(f"BOARD-RITE: column of issue #{number} not verified: {error}")
            continue
        ready, here = card.index("ready"), card.position
        if not card.is_open or ready is None or here is None or here >= ready:
            continue
        name = card.walk[ready][1]
        fix = f"python3 {shlex.quote(str(MOVER_PATH))} {card.url} --to ready"
        if where != Path(payload.get("cwd") or "."):      # the script reads the config from where it runs
            fix = f"(cd {shlex.quote(str(where))} && {fix})"
        facts = (f'issue #{card.number} "{card.title}" ({card.url}) is in \'{card.status or "no status"}\' '
                 f"on board {card.board}, and its branch comes after '{name}'.")
        if waived or mode == MODE_INFORM:
            notes.append(f"BOARD-RITE (advisory): {facts} Move it: {fix}")
            continue
        return {"hookSpecificOutput": {
            "hookEventName": EVENT,
            "permissionDecision": "deny",
            "permissionDecisionReason": (
                f"BOARD-RITE: branch denied — {facts}\n"
                f"1. Move the card: {fix}\n"
                "2. Once the user has approved the plan, run the same script with --to in_progress, then "
                "create the branch.\n"
                f"If this is not the issue the branch is for, or the user waived the board, prefix the git "
                f"command with {MODE_ENV}={MODE_INFORM}."),
        }}
    if not notes:
        return None
    text = "\n".join(notes)
    return {"hookSpecificOutput": {"hookEventName": EVENT, "additionalContext": text}, "systemMessage": text}


def read_payload(stream) -> "dict | None":
    try:
        payload = json.load(stream)
    except ValueError:
        return None
    return payload if isinstance(payload, dict) else None


def selftest() -> int:
    import io
    import tempfile
    mover = load_mover()
    if mover is None:
        print(f"selftest FAILED: script not found at {MOVER_PATH}")
        return 1
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp).resolve() / "app"
        for directory in (repo / ".git", repo / ".github", repo / "src"):
            directory.mkdir(parents=True)
        (repo / ".github/backlog.yml").write_text(
            "repo: acme/app\nproject:\n  owner: acme\n  number: 1\n", encoding="utf-8")

        class Recorder:
            """The real read_card over a fake board, counting lookups."""

            def __init__(self, **board):
                self.board, self.lookups = mover.FakeBoard(**board), []

            BoardError = mover.BoardError

            def read_card(self, number, where):
                self.lookups.append(number)
                return mover.read_card(number, where, run=self.board)

        def run(command, mode="", cwd=repo, tool="Bash", **board):
            recorder = Recorder(**board)
            got = evaluate({"tool_name": tool, "cwd": str(cwd), "tool_input": {"command": command}},
                           lambda: recorder, mode=mode)
            kind = None
            if got:
                kind = got["hookSpecificOutput"].get("permissionDecision", "note")
            return kind, recorder.lookups, got

        create = "git switch -c backlog/7-fix"
        for command in [
                create, "git switch --create=backlog/7-fix", "git checkout -b backlog/7-fix origin/main",
                "git checkout -q -b backlog/7", "git worktree add -b backlog/7-fix ../wt",
                "git worktree add ../wt -b 'backlog/7-fix' origin/main", f"rtk {create}", f"rtk proxy {create}",
                f"/usr/bin/{create}", f"git fetch && {create}", f"git fetch\n{create}", f"(cd src && {create})",
                "cat > note <<'EOF'\nit's text\nEOF\n" + create, f"if true; then {create}; fi",
                f"git -c core.pager=cat -C {repo} switch -c backlog/7-fix"]:
            check(f"denied before Ready: {command!r}".replace(str(repo), "<repo>"),
                  run(command)[:2] == ("deny", ["7"]))
        for command in [
                "git switch backlog/7-fix", "git switch -c feature/7-fix", "git push -u origin backlog/7-fix",
                'git commit -m "git switch -c backlog/7-fix"', "echo git switch -c backlog/7-fix",
                "git commit -F - <<'EOF'\ngit switch -c backlog/7-fix\nEOF", "git switch -c backlog/cleanup",
                "git worktree list backlog/7-fix", "# git switch -c backlog/7-fix", "git log 'unbalanced backlog/7"]:
            check(f"silent, no lookup: {command!r}", run(command)[:2] == (None, []))
        for status in ("Ready", "In progress", "In review", "Done"):
            check(f"allowed in {status}", run(create, status=status)[:2] == (None, ["7"]))
        check("a card with no status is denied", run(create, status=None)[0] == "deny")
        check("a closed issue is allowed", run(create, state="CLOSED")[0] is None)
        check("a board without Ready is allowed", run(create, columns=("Backlog", "Done"))[0] is None)
        check("another tool is ignored", run(create, tool="Write")[:2] == (None, []))
        check("the second branch of a command is measured too",
              run("git switch -c backlog/x && " + create)[0] == "deny")

        kind, _, got = run(create)
        reason = got["hookSpecificOutput"]["permissionDecisionReason"]
        check("the reason carries issue, column, command and waiver, within 20 lines and 2000 characters",
              all(part in reason for part in ("acme/app/issues/7", "'Backlog'", str(MOVER_PATH), "--to ready",
                                              f"{MODE_ENV}={MODE_INFORM}"))
              and len(reason) <= 2000 and reason.count("\n") < 20)
        there = run(f"cd src && {create}")[2]["hookSpecificOutput"]["permissionDecisionReason"]
        check("the command runs where the branch would be, when that is not the cwd",
              f"(cd {repo / 'src'} && python3 " in there and "(cd " not in reason)
        for name, args in {"no network": {"down": True}, "issue off the board": {"boards": (("other", 2),)},
                           "no config": {"cwd": tmp}, "cwd that is gone": {"cwd": repo / "gone"}}.items():
            kind, _, got = run(create, **args)
            check(f"{name}: allowed with a message", kind == "note" and "not verified" in got["systemMessage"])
        check("a directory in a shell variable: allowed with a message, no lookup",
              run(f'cd "$dir" && {create}')[:2] == ("note", []))
        check("a number in a shell variable: allowed with a message, no lookup",
              all(run(f"git switch -c {name}")[:2] == ("note", [])
                  for name in ("backlog/$n-fix", '"backlog/${url##*/}-fix"')))
        check("inform mode never denies, and informs", run(create, mode=MODE_INFORM)[0] == "note")
        check("the prefix waives one command", run(f"{MODE_ENV}={MODE_INFORM} {create}")[0] == "note")
        check("a misspelt mode still denies", run(create, mode="informar")[0] == "deny")
        check("a missing script is silent", evaluate(
            {"tool_name": "Bash", "cwd": str(repo), "tool_input": {"command": create}}, lambda: None) is None)
    for raw in ("[]", '"x"', "", "null", "{bad"):
        check(f"malformed payload is ignored: {raw!r}", read_payload(io.StringIO(raw)) is None)
    check("tool_input that is not an object is ignored",
          evaluate({"tool_name": "Bash", "tool_input": "x"}, lambda: None) is None)
    print()
    if failed:
        print("selftest FAILED: " + "; ".join(failed))
        return 1
    print(f"selftest OK: {count} decisions")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if args == ["--selftest"]:
        return selftest()
    if args:
        print(f"usage: {sys.argv[0]} [--selftest]", file=sys.stderr)
        return 2
    payload = read_payload(sys.stdin)
    result = evaluate(payload, load_mover) if payload else None
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
