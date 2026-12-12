#!/usr/bin/env python3
"""PreToolUse hook (Skill, Write, Edit, MultiEdit) — recalls the `ui-design` skill when a screen is written.

The skill's description loads it when a request talks about a screen, and misses the request that only names
a feature ("a date filter on the list"): 0 of 2 fresh sessions on 2026-12-12 (issue #311). The first write of
a screen file is the moment that does not depend on how the request was worded.

    Skill tool loading `ui-design`                         remembered, silent
    first screen file, skill available and not loaded      the write runs, and the context gets one reminder
    any later screen file of the session                   silent
    other files; tests, stories and generated output       silent
    project where the skill is not available               silent

It informs and never denies: a path says "this is a screen", not "this change alters what a person sees".

STATE: one empty file per session in the temporary directory, created exclusively, so two parallel writes give
one reminder. A subagent has a context of its own and counts apart. The transcript is never read.

AVAILABLE means the plugin is enabled in the project's or the user's settings, the most local answer winning,
or the skill's folder sits under `.claude/skills` of either.

WHAT THIS HOOK DOES NOT COVER
    - A screen written through Bash, or one in a language it does not list (a template rendered by a backend).
    - A skill the user loaded by typing its slash command: no Skill tool event exists, so the reminder comes
      anyway, and its text says to carry on when the skill is already loaded.
    - A plugin enabled only by a command-line flag or by managed settings: it reads as not available.
    - Whether the skill, once recalled, was followed.

Modes: (default) read one payload from stdin   |   --selftest assert the decisions in a temporary directory.
"""

import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

EVENT = "PreToolUse"
SKILL = "ui-design"
PLUGIN = "ai-skills-frontend"
SCREEN = re.compile(r"\.(tsx|jsx|vue|svelte|astro|html|css|scss|sass|less)$", re.IGNORECASE)
NOT_A_SCREEN = re.compile(
    r"\.(test|spec|stories|story|d)\.[a-z]+$|\.min\.[a-z]+$|"
    r"(^|/)(tests?|e2e|__tests__|__mocks__|node_modules|dist|build|coverage|generated|__generated__|\.[^/]+)/",
    re.IGNORECASE)


def is_screen(path: str, root: Path) -> bool:
    """Directories are judged inside the project: a checkout that lives under `~/build/` is not generated."""
    path = path.replace("\\", "/")
    base = str(root).replace("\\", "/").rstrip("/") + "/"
    inside = path[len(base):] if path.startswith(base) else path.rsplit("/", 1)[-1]
    return bool(SCREEN.search(inside)) and not NOT_A_SCREEN.search(inside)


def skill_name(root: Path, home: Path) -> "str | None":
    """The name to load the skill by, or None when this project does not have it."""
    for settings in (root / ".claude/settings.local.json", root / ".claude/settings.json",
                     home / ".claude/settings.json"):
        try:
            plugins = json.loads(settings.read_text(encoding="utf-8"))["enabledPlugins"]
            answers = [on for name, on in plugins.items() if name.split("@")[0] == PLUGIN]
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            continue
        if answers:
            if any(answers):
                return f"{PLUGIN}:{SKILL}"
            break
    if any((base / ".claude/skills" / SKILL / "SKILL.md").is_file() for base in (root, home)):
        return SKILL
    return None


def first_time(payload: dict, state: Path) -> bool:
    """Marks this context and says whether it was unmarked."""
    context = f"{payload['session_id']}/{payload.get('agent_id') or ''}"
    marker = state / f"ui-design-reminder-{hashlib.sha256(context.encode()).hexdigest()[:24]}"
    try:
        os.close(os.open(marker, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
    except FileExistsError:
        return False
    return True


def evaluate(payload: dict, root: Path, home: Path, state: Path) -> "dict | None":
    given = payload.get("tool_input")
    if not isinstance(given, dict) or not payload.get("session_id"):
        return None
    if payload.get("tool_name") == "Skill":
        if str(given.get("skill")).split(":")[-1] == SKILL:
            first_time(payload, state)
        return None
    path = given.get("file_path")
    if not isinstance(path, str) or not is_screen(path, root):
        return None
    name = skill_name(root, home)
    if name is None or not first_time(payload, state):
        return None
    return {"hookSpecificOutput": {"hookEventName": EVENT, "additionalContext": (
        f"UI-DESIGN: {path} is a screen file and the `{name}` skill was not loaded in this session. If this "
        "work changes anything a person sees, load it now with the Skill tool, before the next write, and "
        "review what you already wrote against it. If it changes nothing visible, or the skill is already "
        "loaded, carry on. This reminder comes once.")}}


def read_payload(stream) -> "dict | None":
    try:
        payload = json.load(stream)
    except ValueError:
        return None
    return payload if isinstance(payload, dict) else None


def selftest() -> int:
    import io
    import subprocess
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        home, root = Path(tmp) / "home", Path(tmp) / "build" / "app"   # `build` above the project on purpose
        for directory in (home / ".claude", root / ".claude"):
            directory.mkdir(parents=True)
        project, local, user = (root / ".claude/settings.json", root / ".claude/settings.local.json",
                                home / ".claude/settings.json")

        def enable(file, on):
            file.write_text(json.dumps({"enabledPlugins": {f"{PLUGIN}@any-marketplace": on}}), encoding="utf-8")

        sessions = iter(range(1000))

        def run(path="src/Page.tsx", session=None, tool="Write", **extra):
            given = {"skill": path} if tool == "Skill" else {"file_path": str(root / path)}
            return evaluate({"tool_name": tool, "session_id": session or f"s{next(sessions)}",
                             "tool_input": given, **extra}, root, home, Path(tmp))

        check("silent where the skill is not available", run() is None)
        enable(user, True)
        check("available through the user's settings", run() is not None)
        enable(project, False)
        check("the project's answer beats the user's", run() is None)
        enable(local, True)
        check("the local answer beats the project's", run() is not None)
        local.write_text("{broken", encoding="utf-8")
        enable(project, True)
        check("a settings file that does not parse is skipped", run() is not None)

        for path in ("src/Page.tsx", "src/Page.jsx", "app/Page.vue", "app/Page.svelte", "index.html", "src/app.CSS",
                     "src/testing/Panel.tsx", "src/builder/Panel.tsx"):
            check(f"a screen: {path}", run(path) is not None)
        for path in ("src/api.ts", "README.md", "server/main.py", "src/Page.test.tsx", "src/Page.spec.jsx",
                     "src/Page.stories.tsx", "src/__tests__/Page.tsx", "tests/fixture.html", "dist/index.html",
                     "node_modules/x/x.css", ".next/page.html", "src/vendor.min.css", "src/css.d.tsx"):
            check(f"not a screen: {path}", run(path) is None)
        for tool in ("Edit", "MultiEdit"):
            check(f"{tool} counts as a write", run(tool=tool) is not None)

        check("one reminder per session", run(session="a") is not None and run("src/Other.tsx", session="a") is None)
        check("a file that is no screen does not spend it",
              run("src/api.ts", session="b") is None and run(session="b") is not None)
        for name in (f"{PLUGIN}:{SKILL}", SKILL):
            check(f"silent after loading {name}",
                  run(name, session=f"c{name}", tool="Skill") is None and run(session=f"c{name}") is None)
        check("another skill does not silence it",
              run("ai-skills-frontend:svg-animation", session="d", tool="Skill") is None and run(session="d") is not None)
        check("a subagent counts apart, and once",
              run(session="a", agent_id="x") is not None and run(session="a", agent_id="x") is None)

        output = run()["hookSpecificOutput"]
        check("the reminder names the skill and the file, and decides nothing",
              f"`{PLUGIN}:{SKILL}`" in output["additionalContext"] and "src/Page.tsx" in output["additionalContext"]
              and set(output) == {"hookEventName", "additionalContext"})
        project.unlink(), user.unlink()
        (root / ".claude/skills" / SKILL).mkdir(parents=True)
        (root / ".claude/skills" / SKILL / "SKILL.md").touch()
        check("a skill installed without the plugin goes by its plain name",
              f"`{SKILL}`" in run()["hookSpecificOutput"]["additionalContext"])

        for payload in ({}, {"tool_name": "Write", "session_id": "e"}, {"session_id": "e", "tool_input": "x"},
                        {"session_id": "e", "tool_input": {"file_path": 3}},
                        {"tool_input": {"file_path": str(root / "src/Page.tsx")}}):
            check(f"ignored: {str(payload).replace(tmp, '<tmp>')}", evaluate(payload, root, home, Path(tmp)) is None)

        def real(raw, **env):
            return subprocess.run([sys.executable, __file__], input=raw, capture_output=True, text=True, check=False,
                                  env={**os.environ, "CLAUDE_PROJECT_DIR": str(root), "TMPDIR": tmp, **env})

        write = json.dumps({"tool_name": "Write", "session_id": "real", "cwd": tmp,
                            "tool_input": {"file_path": str(root / "src/Page.tsx")}})
        got = real(write)
        check("the real entry point prints the reminder as JSON",
              got.returncode == 0 and "additionalContext" in json.loads(got.stdout or "{}").get("hookSpecificOutput", {}))
        got = real(json.dumps({"tool_name": "Write", "session_id": "bad\udc00", "tool_input":
                               {"file_path": str(root / "src/Page.tsx")}}))
        check("an internal failure never costs the write", (got.returncode, got.stdout) == (0, ""))
    for raw in ("[]", '"x"', "", "null", "{bad"):
        check(f"malformed payload is ignored: {raw!r}", read_payload(io.StringIO(raw)) is None)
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
    if payload is None:
        return 0
    try:
        root = Path(os.environ.get("CLAUDE_PROJECT_DIR") or payload.get("cwd") or ".")
        result = evaluate(payload, root, Path.home(), Path(tempfile.gettempdir()))
    except Exception as error:  # a reminder must never cost the write it comments on
        print(f"ui-design-reminder: {error!r}", file=sys.stderr)
        return 0
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
