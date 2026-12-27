#!/usr/bin/env python3
"""PreToolUse hook (Bash) — nothing is published with an AI signature.

The rule lives in the `conventional-commit` skill. As text alone it is skipped: the default instruction
of the tool asks for the signature, and a template or a script repeats it unread. A publishing command is
where the text and the act meet, so that is where this hook looks:

    a signature in the text about to be published      the command is DENIED; the reason quotes the line
    a text file that could not be read                 the command runs, with a message: not checked
    any other command                                  silent

WHAT COUNTS AS PUBLISHING: `git commit|tag|merge|notes`, `gh pr|issue|release|gist create|edit|comment|
review|merge|close`, `gh api`, alone or inside `bash -c`, a heredoc or a chain.

WHERE THE TEXT IS READ: the command itself (inline text and heredocs), the file given to `-F`, `--file`,
`--body-file`, `--notes-file`, `$(cat <file>)` or `field=@<file>`, and the shell scripts the command runs,
with the same places inside them, three levels deep. A variable is resolved when the same text or the
environment assigns it.

WHAT COUNTS AS A SIGNATURE: a line, not a word: a co-author trailer naming an AI, "Generated with <tool>",
"This issue was written by an AI agent" and the like, at the start of a line or of a quoted argument. A
text that talks about the tool, or quotes a signature in backticks, passes.

WAIVER: `ATTRIBUTION_RITE_MODE=inform`, exported or prefixed to one command, for a project whose rules
require the use of AI to be declared, once the person said yes. The hook then informs instead of denying.
Any other value is the default mode, so a typo opens nothing.

WHAT THIS HOOK DOES NOT COVER
    - A text built while the command runs, piped in, or written by a program that is not a shell script.
    - Commits already made: `git push`, and the message GitHub builds when it squashes a pull request.
    - A browser form, an MCP tool, or a session that did not wire it (another profile, Windows beside WSL).
      There the `attribution` key of the settings does the work: docs/en/SETUP.md.

It reads local files, calls no network and persists nothing.

Wiring (~/.claude/settings.json):

    {"matcher": "Bash",
     "hooks": [{"type": "command",
                "command": "python3 ~/ai-skills/claude/global/hooks/attribution-rite.py", "timeout": 10}]}

Modes: (default) read one payload from stdin   |   --selftest assert the decisions.
"""

import json
import os
import re
import sys
from pathlib import Path

MODE_ENV = "ATTRIBUTION_RITE_MODE"
MODE_INFORM = "inform"
EVENT = "PreToolUse"
MAX_BYTES = 1_000_000
MAX_DEPTH = 3

TOOLS = (r"(?:claude|anthropic|chatgpt|openai|gpt-?\d|codex|(?:github )?copilot|gemini|cursor|devin|aider|"
         r"windsurf)\b")
BARE_AI = r"(?:an? )?(?:AI|artificial intelligence|LLM)(?: (?:coding |code )?(?:agent|assistant|tool|model))?\b"
ARTIFACT = r"(?:issue|pull request|PR|commit|comment|review|release|tag|text|description|change|code)"
VERB = r"(?:generated|created|written|made|authored|produced|opened)"
# The start of a line or of a quoted argument, then anything that is not text (an emoji, a list mark).
START = r"""(?:^|(?<!grep=)(?<!grep )["']|\\n)[^\w\n`"']*"""
SIGNATURE = re.compile(
    START + r"(?:"
    rf"co-?authored-by:[^\n]*(?:{TOOLS}|noreply@anthropic\.com)"
    rf"|claude-session:"
    rf"|{VERB} (?:with|by|using) (?:the )?\[?{TOOLS}"
    rf"|(?:this|the) {ARTIFACT} (?:was|is|has been) {VERB} (?:with|by|using) (?:\[?{TOOLS}|{BARE_AI})"
    rf"|{VERB} (?:with|by|using) {BARE_AI}(?=[\s.!\"')]*$)"
    r")[^\n\"]*", re.IGNORECASE | re.MULTILINE)

PUBLISH = re.compile(
    r"\bgit(?:\s+-[cC]\s+\S+|\s+--?[\w-]+(?:=\S+)?)*\s+(?:commit|tag|merge|notes)\b"
    r"|\bgh\s+(?:(?:-R|--repo)[\s=]\S+\s+)?(?:pr|issue|release|gist)\s+(?:create|new|edit|comment|review|merge|close)\b"
    r"|\bgh\s+api\b")
WORD = r"""("[^"\n]*"|'[^'\n]*'|[^\s;&|()<>"']+)"""
TEXT_FILE = re.compile(rf"(?:\s(?:-F|--file|--body-file|--notes-file)(?:=|\s+)|\$\(\s*(?:cat\s+|<\s*))(?!<<){WORD}")
FIELD_FILE = re.compile(r"""[\w\[\].-]+=@(.+)""")
SCRIPT = re.compile(rf"(?:^|[;&|(\"'\n]|\b(?:then|do|else|rtk|exec|env|time)\s)\s*(?:\w+=\S*\s+)*"
                    rf"(?:(?:\S*/)?(?:bash|sh|zsh|dash)\s+(?:-[a-bd-z]+\s+)*|(?:source|\.)\s+|(?=\S+\.sh\b)){WORD}")
WRITTEN = re.compile(rf">>?\s*{WORD}")
CHANGE_DIR = re.compile(rf"\bcd\s+{WORD}")
ASSIGNED = re.compile(rf"(?:^|[\s;])([A-Za-z_]\w*)={WORD}")
VARIABLE = re.compile(r"\$(?:(\w+)|\{(\w+)\})")


class Reader:
    """Follows a command to the texts it publishes, collecting signatures and unread files."""

    def __init__(self, cwd: str):
        self.cwd = Path(cwd)
        self.found: "list[tuple[str, str]]" = []    # (where, line)
        self.unread: "list[str]" = []
        self.seen: "set[Path]" = set()

    def scan(self, text: str, where: str, names: "dict[str, str]", folders: "list[Path]", depth: int = 0) -> None:
        text = text.replace("\\\n", " ")
        names = dict(names)
        for match in ASSIGNED.finditer(text):
            names[match[1]] = self.expand(match[2].strip("\"'"), names)
        folders = folders + [folder / self.expand(match[1].strip("\"'"), names)
                             for match in CHANGE_DIR.finditer(text) for folder in folders[:1]]
        written = {self.expand(match[1].strip("\"'"), names) for match in WRITTEN.finditer(text)}
        if PUBLISH.search(text):
            self.collect(text, where)
            for match in TEXT_FILE.finditer(text):
                name = self.expand(match[1].strip("\"'"), names)
                if match[0].lstrip().startswith("-F") and "=" in name:
                    field = FIELD_FILE.fullmatch(name)
                    if not field:                          # `gh api -F key=value`
                        continue
                    name = field[1]
                if name == "-" or name in written:         # its text is in this same command
                    continue
                content = self.read(name, folders)
                if content is not None:
                    self.collect(content, name)
        for match in SCRIPT.finditer(text):
            name = self.expand(match[1].strip("\"'"), names)
            if name in written or name.startswith("-"):
                continue
            content = self.read(name, folders, script=True) if depth < MAX_DEPTH else None
            if content is not None:
                self.scan(content, name, names, folders, depth + 1)

    def collect(self, text: str, where: str) -> None:
        for match in SIGNATURE.finditer(text):
            line = re.sub(r"['\"]\)?$", "", match[0].strip().lstrip("\"'").removeprefix("\\n").strip())[:160]
            if (where, line) not in self.found:
                self.found.append((where, line))

    def expand(self, name: str, names: "dict[str, str]") -> str:
        name = VARIABLE.sub(lambda m: names.get(m[1] or m[2], os.environ.get(m[1] or m[2], m[0])), name)
        return os.path.expanduser(name)

    def read(self, name: str, folders: "list[Path]", script: bool = False) -> "str | None":
        for folder in folders:
            path = folder / name
            try:
                if not path.is_file():
                    continue
                if script:                                 # a script that runs itself ends here
                    if path.resolve() in self.seen:
                        return None
                    self.seen.add(path.resolve())
                if path.stat().st_size <= MAX_BYTES:
                    return path.read_text(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                continue
        if name not in self.unread and not script:
            self.unread.append(name)
        return None


def evaluate(payload: dict, mode: "str | None" = None) -> "dict | None":
    """The whole decision, isolated from stdin and stdout so the selftest can drive it."""
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if payload.get("tool_name") != "Bash" or not isinstance(command, str):
        return None
    cwd = payload.get("cwd")
    reader = Reader(cwd if isinstance(cwd, str) and cwd else os.getcwd())
    reader.scan(command, "the command", {}, [reader.cwd])
    mode = mode if mode is not None else os.environ.get(MODE_ENV, "").strip().lower()
    waived = mode == MODE_INFORM or re.search(rf"(?:^|[\s;&|(]){MODE_ENV}={MODE_INFORM}\s", command)
    if reader.found:
        lines = "\n".join(f'  "{line}" in {where}' for where, line in reader.found[:5])
        if not waived:
            return {"hookSpecificOutput": {
                "hookEventName": EVENT,
                "permissionDecision": "deny",
                "permissionDecisionReason": (
                    f"ATTRIBUTION-RITE: denied, the text to publish carries an AI signature:\n{lines}\n"
                    "Remove it from the text, and from the script or template it comes from, then run again. The "
                    "person is the author; the rule is in the conventional-commit skill.\n"
                    "If the target project requires the use of AI to be declared, stop and ask the person; after "
                    f"their yes, prefix the command with {MODE_ENV}={MODE_INFORM}."),
            }}
        text = f"ATTRIBUTION-RITE (advisory): published with an AI signature:\n{lines}"
    elif reader.unread:
        text = "ATTRIBUTION-RITE: not checked for an AI signature, could not read: " + ", ".join(reader.unread[:5])
    else:
        return None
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
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    trailer = "Co-Authored-By: Claude Opus <noreply@anthropic.com>"
    footer = "\U0001f916 Generated with [Claude Code](https://claude.com/claude-code)"
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp).resolve()
        files = {"signed.md": f"Fixes the build.\n\n{footer}\n", "clean.md": "Fixes the build.\n",
                 "ship.sh": f'git commit -m "fix" -m "{trailer}"\n', "outer.sh": f"S={home}\nbash $S/ship.sh\n",
                 "body.sh": "S=.\ngh pr create --body-file $S/signed.md\n", "clean.sh": "git commit -F clean.md\n",
                 "prints.sh": f"echo '{trailer}'\n", "loop.sh": "bash loop.sh\n"}
        for name, content in files.items():
            (home / name).write_text(content, encoding="utf-8")
        (home / "sub").mkdir()

        def run(command, mode="", tool="Bash"):
            got = evaluate({"tool_name": tool, "cwd": str(home), "tool_input": {"command": command}}, mode=mode)
            return got["hookSpecificOutput"].get("permissionDecision", "note") if got else None

        for command in [
                f'git commit -m "fix" -m "{trailer}"', f"git commit -F - <<'EOF'\nfix\n\n{trailer}\nEOF",
                f'git -C sub -c user.name=x commit -m "$(cat <<\'EOF\'\nfix\n\n{trailer}\nEOF\n)"',
                f'git commit -m "fix\\n\\n{trailer}"', f'git tag -a v1 -m "{footer}"', "git commit -F signed.md",
                "git commit --file=signed.md", f'gh pr create --title x --body "{footer}"',
                "gh pr create --body-file signed.md", "gh pr edit 3 --body-file 'signed.md'",
                "gh issue create --title x -F signed.md", 'gh issue comment 3 --body "$(cat signed.md)"',
                "gh issue create --body 'This issue was written by an AI coding agent (Claude Code).'",
                'gh pr review 3 --comment --body "Written by Claude"', "gh release create v1 --notes-file signed.md",
                "gh -R acme/app issue edit 3 --body-file signed.md", "gh api repos/a/b/issues -F body=@signed.md",
                "cd sub && git commit -F ../signed.md", f"F={home}/signed.md; gh pr create --body-file $F",
                f"printf '%s\\n' '{footer}' > new.md && gh pr create --body-file new.md",
                "bash ship.sh", "bash -x ./ship.sh", "./ship.sh", "bash outer.sh", "bash body.sh",
                "bash -c 'bash ship.sh'", "git fetch && bash ship.sh", 'git commit -m "Made with AI"',
                'git commit -m "fix" --trailer "Co-authored-by: Copilot <copilot@github.com>"']:
            check(f"denied: {command!r}".replace(str(home), "<tmp>"), run(command) == "deny")
        for command in [
                'git commit -m "docs: how to use Claude Code"', "git commit -F clean.md", "bash clean.sh",
                'git commit -m "fix: drop `Co-Authored-By: Claude` from the template"',
                'git commit -m "feat: AI model picker"', 'git commit -m "Co-Authored-By: Ana <ana@example.com>"',
                'git commit -m "Generated with protoc"', 'git commit -m "Made with AI detection in mind"',
                f"git tag -l && git log --grep='{trailer}'", "bash gone.sh",
                f"echo '{trailer}'", f"git log --grep='{trailer}'", "cat signed.md", "bash prints.sh", "cat ship.sh",
                "bash loop.sh", "gh pr view 3", "gh api repos/a/b -F per_page=5", "ls", "git status"]:
            check(f"silent: {command!r}", run(command) is None)
        check("a file that cannot be read: allowed with a message", run("gh pr create --body-file gone.md") == "note")
        check("a file named by an unknown variable: allowed with a message",
              run('git commit -F "$UNSET_NAME_X/m.txt"') == "note")
        check("inform mode never denies, and informs", run("git commit -F signed.md", MODE_INFORM) == "note")
        check("the prefix waives one command", run(f"{MODE_ENV}={MODE_INFORM} git commit -F signed.md") == "note")
        check("a misspelt mode still denies", run("git commit -F signed.md", "informar") == "deny")
        check("another tool is ignored", run("git commit -F signed.md", tool="Write") is None)
        reason = evaluate({"tool_name": "Bash", "cwd": str(home), "tool_input": {"command": "git commit -F signed.md"}},
                          mode="")["hookSpecificOutput"]["permissionDecisionReason"]
        check("the reason carries the line, the file and the waiver",
              all(part in reason for part in (footer, "signed.md", f"{MODE_ENV}={MODE_INFORM}")))
    for raw in ("[]", '"x"', "", "null", "{bad"):
        check(f"malformed payload is ignored: {raw!r}", read_payload(io.StringIO(raw)) is None)
    check("tool_input that is not an object is ignored", evaluate({"tool_name": "Bash", "tool_input": "x"}) is None)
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
    result = evaluate(payload) if payload else None
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
