#!/usr/bin/env python3
"""PreToolUse hook (Bash) — a pull request of the backlog rite carries the line of the quality score (#476).

The `execute-backlog` skill sends the code of a change to a reviewer and writes one line, `Quality: ...`, in the pull
request. As text alone that step is skipped, and the command that opens the pull request is where its absence shows:

    a valid line in the text of the pull request           silent
    no valid line, and the text was read whole             the command is DENIED, the push in it included
    no valid line, and the text was not read whole         the command runs, with a message: not checked
    quality-gate.py missing or broken                      the command runs, with a message: not checked
    a branch that does not start with `backlog/`, or a     silent
    branch that cannot be found; any other command

The form of the line is judged by `line_problem` of skills/execute-backlog/references/quality-gate.py, found relative to
this file, so it has one implementation. Each pull request is judged by its own text.

WHAT IS RECOGNISED: `gh pr create|new`, also behind `rtk`, `env`, `VAR=value`, `time`, `timeout`, with `-R`, inside
`$(...)`, `if`, a chain, `bash -c`, `bash <<EOF` and the shell scripts the command runs, three levels deep.
THE BRANCH: `--head`, else the one the command created or switched to, else HEAD of the folder the command is in.
READ WHOLE: no text at all (`--fill`, `--web`); `--body` literal or heredoc; a file of `--body-file`, `-F` or `$(cat f)`
that the command does not write, or writes only with literal text (`cat` with a heredoc, `echo`, `printf`).
NOT READ WHOLE: `>>`, a pipe, a file that cannot be opened, an unresolved variable, a redirect of any other program, and
a file named by a program earlier in the command (readers such as `cat`, `grep`, `git` and `gh` apart).

WAIVER: `QUALITY_RITE_MODE=inform`, exported or prefixed to the command, for a mistake of this hook and only after the
person's yes. The hook then informs instead of denying, in the whole command. Any other value is the default mode, so a
typo opens nothing.

WHAT THIS HOOK DOES NOT COVER
    - Whether the line is true, or is of the final version of the change. An example line quoted in the text counts.
    - `git push` alone, `gh pr edit`, `gh api`, an MCP tool, a browser, a branch with another name, a session that
      did not wire it.
    - The shell is read only in part. No pull request is seen behind `eval`, an alias, a function, `xargs`, backticks
      or a program that calls `gh`. A branch made by `git worktree add` is not seen. `$(...)` without quotes, `$'...'`,
      `${X:-...}` and process substitution end as "not checked" or silent. So does a script that uses its arguments.
    - A program that writes the file of the text without naming it (`make`, a compiled tool) is not noticed, and the
      older file on disk is judged.
    - `cd` or `git switch` that fails while the command runs is taken as done.

It reads local files, calls no network and persists nothing.

Wiring (~/.claude/settings.json):

    {"matcher": "Bash",
     "hooks": [{"type": "command",
                "command": "python3 ~/ai-skills/claude/global/hooks/quality-rite.py", "timeout": 10}]}

Modes: (default) read one payload from stdin   |   --selftest assert the decisions.
"""

import importlib.util
import json
import os
import re
import shlex
import sys
from pathlib import Path

MODE_ENV = "QUALITY_RITE_MODE"
MODE_INFORM = "inform"
EVENT = "PreToolUse"
HERE = Path(__file__).resolve()
GATE_PATH = HERE.parents[3] / "skills/execute-backlog/references/quality-gate.py"   # from the repository root
PREFIX = "backlog/"

MAY_OPEN = re.compile(r"\bgh\b[\s\S]*\bpr\b")
HEAD_FLAG = re.compile(r"(?:--head|-H)[ =]\S*backlog/")
OPENS = re.compile(r"\bgh\s[^\n;&|]*\bpr\s+(?:create|new)\b")
HEREDOC = re.compile(r"(?<!<)<<(?!<)(-)?[ \t]*(['\"\\]?)([\w.-]+)['\"]?(.*)\n([\s\S]*?)^(?(1)\t*)\3$", re.MULTILINE)
# a comment, found outside quotes: what group 1 matches is kept
COMMENT = re.compile(r"""('[^']*'|"(?:\\.|[^"\\])*"|\\.|\$#)|(?<![^\s;&|()])#[^\n]*""")
LITERAL = "\ufdd0"                                                    # stands for a `$` the shell does not expand
OPERATORS = ";&|()<>\n"
REDIRECTS = {">", ">>", ">|", "&>", "<", "<<<", ">&", "<&"}
GLUED = re.compile(r"(.*[^&<>])(>>|>\||>|<<<|<)")                    # `)>`: the end of a group and a redirect
ASSIGNMENT = re.compile(r"([A-Za-z_]\w*)(\+?)=([\s\S]*)")
WRAPPERS = {"rtk", "proxy", "env", "command", "time", "timeout", "sudo", "nice", "nohup", "exec", "export", "local",
            "!", "{", "if", "then", "do", "else", "elif", "while", "until"}
WITH_OPTIONS = {"env", "time", "timeout", "command", "sudo", "nice"}     # wrappers that take options of their own
READERS = {"cat", "wc", "head", "tail", "grep", "ls", "test", "[", "diff", "git", "gh", "echo", "printf"}
ARGUMENT = re.compile(r"\$\{?[1-9@*#]|\bcase\b")                     # a script that depends on its arguments
SHELLS = {"bash", "sh", "zsh", "dash"}
CAT = re.compile(r"\$\(\s*(?:cat\s+|<\s*)([^\s()]+)\s*\)")          # `$(cat file)`, `$(<file)`, `$(cat <<EOF)`
UNKNOWN = re.compile(r"\$(?:[\w({]|$)")
# in a heredoc the shell expands, only these can hide the line
HIDDEN = re.compile(r"\$\(\s*(?:cat\b|<)|^[ \t>*_-]*\$[\w({]|Quality:.*(?<!\\)\$[\w({]", re.MULTILINE)
# the flags of `gh pr create` that take a value; only head, body and file are read
FLAGS = {"--head": "head", "-H": "head", "--body": "body", "-b": "body", "--body-file": "file", "-F": "file",
         **dict.fromkeys("--repo -R --title -t --base -B --label -l --assignee -a --reviewer -r --milestone -m "
                         "--project -p --template -T --recover".split(), "other")}


def load(path):
    """Import a shipped script by path; its name has a hyphen."""
    spec = importlib.util.spec_from_file_location(path.stem.replace("-", "_"), path)
    module = importlib.util.module_from_spec(spec)
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


def simple_commands(text):
    """(words, redirects, how it ended) of each simple command, as board-rite splits them, operators kept."""
    lexer = shlex.shlex(text, posix=True, punctuation_chars=OPERATORS)
    lexer.whitespace, lexer.whitespace_split, lexer.commenters = " \t\r", True, ""
    words, redirects, operator = [], [], None
    for token in lexer:
        glued = GLUED.fullmatch(token) if token and not token.strip(OPERATORS) else None
        if glued:
            yield words, redirects, glued[1]
            words, redirects, token = [], [], glued[2]
        if token in REDIRECTS:
            operator = "2>" if words[-1:] == ["2"] else token
            if words and words[-1].isdigit():
                words.pop()
        elif token and not token.strip(OPERATORS):
            yield words, redirects, token
            words, redirects = [], []
        elif operator:
            redirects.append((operator, token))
            operator = None
        else:
            words.append(token)
    yield words, redirects, ""


def without_comment(found):
    """A match of COMMENT: what is quoted stays, with its literal `$` marked; the comment goes."""
    kept = found[1] or ""
    if kept.startswith("'"):
        return kept.replace("$", LITERAL)
    return re.sub(r"\\([\s\S])", lambda pair: LITERAL if pair[1] == "$" else pair[0], kept)


def tree_of(folder):
    """The work tree a folder belongs to."""
    path = Path(folder)
    return next((d for d in [path, *path.parents] if (d / ".git").exists()), path)


def head_of(folder):
    """The branch of HEAD, read from the files; "" when there is none."""
    if not os.path.isdir(folder):                   # a folder in a variable, or not made yet
        return ""
    try:
        tree = tree_of(folder)
        git = tree / ".git"
        if git.is_file():                           # a linked work tree
            git = tree / git.read_text(encoding="utf-8").partition("gitdir:")[2].strip()
        return (git / "HEAD").read_text(encoding="utf-8").strip().partition("ref: refs/heads/")[2]
    except (OSError, ValueError):
        return ""


def unread_opens(text, branch):
    """Whether a text this hook could not follow opens a pull request of the rite."""
    return OPENS.search(text) and (branch.startswith(PREFIX) or HEAD_FLAG.search(text))


class Walk:
    """Goes through the simple commands once: folder, variables, branch, files written, pull requests."""

    def __init__(self, rite, cwd):
        self.reader, self.max_depth = rite.Reader(cwd), rite.MAX_DEPTH
        self.start, self.folder, self.names, self.switched = cwd, cwd, {}, {}
        self.back, self.pushed = cwd, ()                              # the folder of `cd -`, and those `pushd` left
        self.files, self.named, self.docs, self.pulls = {}, [], {}, []
        self.waived = False

    def state(self):
        """What a subshell or a script does not give back."""
        return self.folder, self.back, self.pushed, dict(self.names), dict(self.switched)

    def restore(self, state):
        self.folder, self.back, self.pushed, self.names, self.switched = state

    def run(self, command, depth=0):
        def keep(found):
            mark = f"__doc{len(self.docs)}__"
            self.docs[mark] = (found[5], bool(found[2]))
            return f" {mark} {found[4]}\n"

        text, found = HEREDOC.subn(keep, command.replace(LITERAL, "$"))
        while found:                                                  # one line may open several
            text, found = HEREDOC.subn(keep, text)
        text = COMMENT.sub(without_comment, text.replace("\\\n", " "))
        stack, printed, piped = [], "", False
        for words, redirects, end in simple_commands(text):
            before = len(self.pulls)
            printed = self.command(words, redirects, printed if piped else None, depth)
            if words[-1:] and words[-1].endswith("$") and end.startswith("("):     # `$(` without quotes cut it
                self.pulls[before:] = [(body, lost or ["$(...)"]) for body, lost in self.pulls[before:]]
            piped = end.strip() == "|"
            for char in end:                                          # a subshell gives nothing back
                if char == "(":
                    stack.append(self.state())
                elif char == ")" and stack:
                    self.restore(stack.pop())

    def path(self, name):
        return name if name.startswith("$") else os.path.normpath(os.path.join(self.folder, name))

    def expand(self, word):
        return self.reader.expand(word, self.names)

    def content(self, name):
        """(text, what of it is unknown) of a heredoc or a file."""
        if name in self.docs:
            body, literal = self.docs[name]
            if literal:
                return body, []
            body = self.expand(body)
            return body, [found[0] for found in HIDDEN.finditer(body)]
        key = self.path(name)
        if key in self.files:
            text, whole = self.files[key]
            return text, [] if whole else [name]
        text = None if "$" in name else self.reader.read(name, [Path(self.folder)])
        if text is None:
            return "", [name]
        return text, [name] if any(os.path.basename(name) in said for said in self.named) else []

    def value(self, word):
        """(text, what of it is unknown) of an argument."""
        word = self.expand(word)
        missing = UNKNOWN.findall(CAT.sub("", word))

        def paste(found):
            text, lost = self.content(found[1])
            missing.extend(lost)
            return text

        return CAT.sub(paste, word), missing

    def command(self, words, redirects, piped, depth):
        """One simple command; returns what it prints, as far as that is literal text."""
        for word in words:                                            # "$(gh pr create ...)"
            inner = word.partition("$(")[2]
            if MAY_OPEN.search(inner) and depth < self.max_depth:
                if OPENS.match(inner.lstrip()) and word.count("(") > word.count(")"):
                    raise ValueError("quotes inside a quoted $(...)")
                self.run(inner.rpartition(")")[0], depth + 1)
        wrapper = False
        while words:
            found = ASSIGNMENT.fullmatch(words[0])
            if found:
                self.waived = self.waived or words[0] == f"{MODE_ENV}={MODE_INFORM}"
                text, missing = self.value(found[3])
                before = self.names.pop(found[1], None)
                if not missing and (before is not None or not found[2]):     # `X+=` adds to what X had
                    self.names[found[1]] = before + text if found[2] else text
            elif wrapper and words[0] in ("-u", "-s", "-C") and len(words) > 1:     # an option with its value
                words = words[1:]
            elif words[0] not in WRAPPERS and not (wrapper and re.match(r"-|\d", words[0])):
                break
            wrapper = wrapper or words[0] in WITH_OPTIONS
            words = words[1:]
        name = os.path.basename(self.expand(words[0])) if words else ""
        args = words[1:]
        docs = [word for word in args if word in self.docs]
        plain = [word for word in args if not word.startswith("-") and word not in self.docs]

        printed, missing = "", []
        if name == "cat":
            sources = docs + plain + [target for operator, target in redirects if operator == "<"]
            read = [self.content(source) for source in sources]
            printed = "".join(text for text, _ in read)
            missing = [m for _, lost in read for m in lost] + plain
        elif name in ("echo", "printf") and args:
            values = [self.value(word) for word in args if name == "printf" or word not in ("-e", "-n")]
            missing = [m for _, lost in values for m in lost]
            texts = [text for text, _ in values] or [""]
            printed = texts[0].replace("\\n", "\n")
            for text in texts[1:]:
                fills = name == "printf" and "%s" in printed
                printed = printed.replace("%s", text, 1) if fills else printed + ("\n" if name == "printf" else " ") + text
            if args[0] == "-v" and args[1:]:
                self.names.pop(args[1], None)
        elif name == "read":
            for word in plain:
                self.names.pop(word, None)
        elif name in ("cd", "pushd", "popd"):
            self.change_folder(name, args, plain)
        elif name == "git":
            self.git(args)
        elif name == "gh":
            self.gh(args, redirects, piped)
        elif name in SHELLS or name in ("source", ".") or name.endswith(".sh"):
            self.script(words, docs, depth)
        if name and name not in READERS:
            said = " ".join([self.expand(a) for a in args] + [self.docs[d][0] for d in docs])
            self.named.append(said)
            for key, (text, _) in list(self.files.items()):
                if os.path.basename(key) in said:
                    self.files[key] = (text, False)

        for operator, target in redirects:
            target = self.expand(target)
            if operator in (">", ">>", ">|", "&>") and target != "/dev/null":
                literal = name in ("cat", "echo", "printf") and not missing and operator != ">>"
                self.files[self.path(target)] = (
                    (printed, True) if literal else (self.content(target)[0] + "\n" + printed, False))
        return printed

    def change_folder(self, name, args, plain):
        here = self.folder
        if name != "cd" and any(re.match(r"[-+]\w", arg) for arg in args):
            here = self.folder = "$pushed"                            # `popd +1`, `pushd -n`: not followed from here on
            self.pushed = (here,)
        elif name == "popd" or name == "pushd" and not args:
            if not self.pushed:                                       # the shell refuses it and stays
                return
            self.folder, self.pushed = self.pushed[-1], self.pushed[:-1]
            if name == "pushd":                                       # with no folder it swaps the last two
                self.pushed += (here,)
        else:
            self.folder = self.back if "-" in args else self.path(self.expand(plain[0] if plain else "~"))
            if name == "pushd":
                self.pushed += (here,)
        self.back = here

    def script(self, words, docs, depth):
        name, args = os.path.basename(words[0]), words[1:]
        if depth >= self.max_depth or name in SHELLS and args and re.fullmatch(r"-[a-z]*n[a-z]*", args[0]):
            return                                                    # `bash -n` only reads the script
        kept = self.state()
        plain = [word for word in args if not word.startswith("-") and word not in self.docs]
        text, missing = "", []
        if name in SHELLS and any(re.fullmatch(r"-[a-z]*c", a) for a in args):
            text = plain[0] if plain else ""
        elif name in SHELLS and not plain:
            text = self.docs[docs[0]][0] if docs else ""
        elif name in SHELLS or name in ("source", "."):
            text, missing = self.content(self.expand(plain[0])) if plain else ("", [])
        else:
            text, missing = self.content(self.expand(words[0]))
        text = text.replace(LITERAL, "$")                             # the script expands what its caller did not
        if ARGUMENT.search(text):
            missing = missing or ["what the script does with its arguments"]
        before = len(self.pulls)
        try:
            self.run(text, depth + 1)
        except ValueError:
            if unread_opens(text, self.branch(self.folder)):
                self.pulls.append(("", ["the script"]))
        if missing:                                                   # what runs is not what is on disk now
            self.pulls[before:] = [(body, lost or missing) for body, lost in self.pulls[before:]]
        if name not in ("source", "."):
            self.restore(kept)

    def git(self, args):
        folder = self.folder
        while args[:1] and args[0].startswith("-"):
            if args[0] == "-C" and len(args) > 1:
                folder = os.path.normpath(os.path.join(folder, self.expand(args[1])))
            args = args[2:] if args[0] in ("-C", "-c") else args[1:]
        verb, rest = (args[0], args[1:]) if args else ("", [])
        if verb not in ("switch", "checkout"):
            return
        create = ("-c", "-C", "--create", "--force-create") if verb == "switch" else ("-b", "-B")
        plain = [word for word in rest if not word.startswith("-")]
        new = next((after for flag, after in zip(rest, rest[1:]) if flag in create), None)
        if new is None and len(plain) == 1 and "--" not in rest:
            if {"-t", "--track"} & set(rest):                         # `origin/x` makes the branch x
                new = plain[0].partition("/")[2]
            elif verb == "switch" or not os.path.exists(os.path.join(folder, plain[0])):
                new = plain[0]
        if rest[-1:] == ["-"]:
            new = "-"
        if new is not None:
            new = self.expand(new)
            self.switched[tree_of(folder)] = "" if new.startswith("$") else new

    def branch(self, folder):
        return self.switched.get(tree_of(folder)) or head_of(folder)

    def gh(self, args, redirects, piped):
        flags, plain, words = {}, [], iter(args)
        for word in words:
            if word in self.docs:
                flags["stdin"] = word
            elif not word.startswith("-"):
                plain.append(word)
            else:
                if not word.startswith("--"):                         # `-dF x`, `-Fx`
                    word = "-" + word[1:].lstrip("dfwe") if len(word) > 2 else word
                    word = word[:2] + "=" + word[2:].removeprefix("=") if len(word) > 2 else word
                flag, joined, value = word.partition("=")
                if flag in FLAGS:
                    key = FLAGS[flag]
                    flags[key] = value if joined else next(words, "")
                    if key in ("body", "file"):
                        flags["text"] = key
                else:
                    flags[flag] = True
        if plain[:2] not in (["pr", "create"], ["pr", "new"]) or {"--help", "-h", "--dry-run"} & set(flags):
            return
        body, missing = "", []
        if flags.get("text") == "body":
            body, missing = self.value(flags["body"])
        elif flags.get("file") == "-":
            source = dict(redirects)
            if "stdin" in flags:
                body, missing = self.content(flags["stdin"])
            elif "<<<" in source:
                body, missing = self.value(source["<<<"])
            elif "<" in source:
                body, missing = self.content(self.expand(source["<"]))
            else:
                body, missing = piped or "", ["stdin"]
        elif "text" in flags:
            body, missing = self.content(self.expand(flags["file"]))
        head = self.expand(flags.get("head", "")).rpartition(":")[2]
        if not head or head.startswith("$"):
            head = self.branch(self.folder)
            if not os.path.isdir(self.folder):                        # the branch of the session is the best guess
                head, missing = head or self.branch(self.start), missing + ["the folder of the command"]
            if head == "-":                                           # `git switch -`: the branch before, not known
                head, missing = PREFIX, missing + ["the branch"]
        if head.startswith(PREFIX):
            self.pulls.append((body, missing))


def note(lines):
    text = "\n".join(dict.fromkeys(lines))
    return {"hookSpecificOutput": {"hookEventName": EVENT, "additionalContext": text}, "systemMessage": text}


def unchecked(why):
    return f"QUALITY-RITE: the quality line was not checked, {why}"


def denial(problem):
    return (
        f"QUALITY-RITE: denied, the pull request has no valid line of the quality score: {problem}.\n"
        "To go on: run the quality review of `execute-backlog` (references/quality-gate.md), put the line that "
        "quality-gate.py prints in the body of this pull request and run the command again.\n"
        "A change without a score: when it has no code, the line is `Quality: none, no code in the change`. "
        "Otherwise ask the person, and they answer.\n"
        "Only the conversation that ran the review writes the line. An agent that only runs commands returns this "
        "message to its caller and writes nothing.\n"
        f"{MODE_ENV}={MODE_INFORM} in front of the command is for a mistake of this hook, only after the person's "
        "yes. It is never a way to send a change with no score.\n"
        "Nothing of this command ran, the push included.")


def evaluate(payload: dict, mode: "str | None" = None, gate_path: Path = GATE_PATH) -> "dict | None":
    """The whole decision, isolated from stdin and stdout so the selftest can drive it."""
    tool_input = payload.get("tool_input")
    command = tool_input.get("command") if isinstance(tool_input, dict) else None
    if payload.get("tool_name") != "Bash" or not isinstance(command, str):
        return None
    cwd = payload.get("cwd")
    cwd = cwd if isinstance(cwd, str) and cwd else os.getcwd()
    try:
        rite = load(HERE.with_name("attribution-rite.py"))
        if not MAY_OPEN.search(command) and not rite.SCRIPT.search(command):
            return None
        walk = Walk(rite, cwd)
        walk.run(command)
    except Exception as error:         # a command this hook cannot follow is never lost to it
        if unread_opens(command, head_of(cwd)):
            return note([unchecked(f"could not read whole: the command ({type(error).__name__})")])
        return None
    if not walk.pulls:
        return None
    try:
        line_problem = load(gate_path).line_problem
        problems = [(line_problem(body), missing) for body, missing in walk.pulls]
    except Exception:
        return note([unchecked("quality-gate.py is missing or broken")])
    mode = mode if mode is not None else os.environ.get(MODE_ENV, "").strip().lower()
    notes = []
    for problem, missing in problems:
        if problem is None:
            continue
        if mode == MODE_INFORM or walk.waived:
            notes.append(f"QUALITY-RITE (advisory): {problem}.")
        elif missing:
            notes.append(unchecked(f"could not read whole: {missing[0]}"))
        else:
            return {"hookSpecificOutput": {"hookEventName": EVENT, "permissionDecision": "deny",
                                           "permissionDecisionReason": denial(problem)}}
    return note(notes) if notes else None


# self-test cases: the command, run in a repository on branch backlog/7-fix
GOOD = "Quality: 95 of 100, minimum 90, 0 serious, passed, 1 reviews, 0 corrected, 1 left"
LOW = "Quality: 80 of 100, minimum 90, 0 serious, passed, 1 reviews, 0 corrected, 1 left"
FREE = "Quality: none, no code in the change"
PR = "gh pr create --title x"
DENIED = [
    # no text, or a text with no line
    f"{PR} --body Fix", f"{PR} --body ''", PR, f"{PR} --fill", f"{PR} --fill-verbose", f"{PR} --web", f"{PR} --editor",
    "gh pr new -t x -b Fix", f'{PR} -b "costs $ 5"', f"{PR} -dF bare.md",
    # behind wrappers and inside other shell
    f"rtk {PR} -b Fix", f"env A=1 {PR} -b Fix", f"time {PR} -b Fix", f"timeout 60 {PR} -b Fix", "gh -R a/b pr create -b Fix",
    f"url=$({PR} -b Fix)", f'echo "$({PR} -b Fix)"', f"if true; then {PR} -b Fix; fi", f"git push -u origin b && {PR} -b Fix",
    'GH=/usr/bin/gh; "$GH" pr create -b Fix', f"git log 2>&1 | head -3; {PR} -b Fix 2>err.log",
    # a file or a heredoc, read whole
    f"{PR} --body-file bare.md", f"{PR} -F bare.md", f"{PR} -Fbare.md", f"{PR} --body-file=bare.md",
    f'{PR} --body "$(cat bare.md)"', f'{PR} --body "$(<bare.md)"', f"{PR} --body-file - < bare.md",
    f"{PR} --body \"$(cat <<'EOF'\nit's a \"fix\" (one)\n\nCloses #7\nEOF\n)\"", f"{PR} -F - <<'EOF'\nFix\nEOF",
    f"cat > n.md <<'EOF'\nFix\nEOF\n{PR} -F n.md", f'B=$(mktemp)\ncat > "$B" <<\'EOF\'\nFix\nEOF\n{PR} -F "$B"',
    f'F=n.md; cat <<EOF > $F\nFix of $HOME here\nEOF\n{PR} --body-file "$F"', f"echo Fix > n.md && {PR} -F n.md",
    f"printf '%s\\n' Fix More > n.md && {PR} -F n.md", f'BODY="$(cat <<\'EOF\'\nFix\nEOF\n)"\n{PR} --body "$BODY"',
    # a line that does not let the change be sent
    f'{PR} --body "{LOW}"', f'{PR} --body "{GOOD.replace("passed", "not passed")}"',
    f"{PR} --body 'Quality: none, too small'", f'{PR} --body "{GOOD.replace("0 serious", "1 serious")}"',
    # the line is somewhere else
    f"{PR} -b Fix && gh issue comment 7 --body '{GOOD}'", f"git commit -m '{GOOD}' && {PR} -b Fix",
    f"{PR} --title '{GOOD}' -b Fix", f"{PR} -b '{GOOD}' && {PR} -b Fix", f"{PR} -b Fix && {PR} -b '{GOOD}'",
    # the branch
    f'{PR} --head "$UNSET_Q" -b Fix', f"{PR} --head me:backlog/9-y -b Fix",
    # programs that do not name the file of the text
    f"python3 check.py && git push && {PR} -F head.md", f"python3 gen.py && {PR} -F bare.md",
    f"bash gone.sh && {PR} -F bare.md",
    # scripts
    f"git fetch  # it's the base\n{PR} -b Fix # don't", "bash noted.sh",
    "bash open.sh", "./open.sh", "source open.sh", f"bash -c '{PR} -b Fix'", f"bash <<'EOF'\n{PR} -b Fix\nEOF",
    "git fetch && bash open.sh",
    f'URL="$({PR} --fill)"', f'export URL="$({PR} -b Fix)"', f"env -u X {PR} --fill", f"timeout -s KILL 60 {PR} --fill",
    f"sudo -u me {PR} --fill", f"cat > a.md <<'A' && cat > n.md <<'B'\n{GOOD}\nA\nFix\nB\n{PR} -F n.md",
    f"bash -c 'B=Fix; {PR} -b \"$B\"'", f"{PR} -b 'costs $5'",
    f"pushd src && popd && {PR} -b Fix", f"cd src; cd - && {PR} -b Fix", f"cat > n.md <<'PR-BODY'\nFix\nPR-BODY\n{PR} -F n.md",
]
SILENT = [
    # a valid line
    f"{PR} --body '{GOOD}'", f"{PR} --body '{FREE}'", f"{PR} -b '- `{GOOD}`'", f"{PR} --body-file good.md",
    f'{PR} -b "\\`{GOOD}\\`"',
    f"{PR} -F good.md", f"{PR} --body-file=good.md", f'{PR} --body "$(cat good.md)"',
    f"{PR} --body \"$(cat <<'EOF'\nFix\n\n{GOOD}\nEOF\n)\"", f"cat > n.md <<'EOF'\nFix \"it\"\n\n{GOOD}\nEOF\nF=n.md; {PR} -F $F",
    f'F=$(mktemp)\ncat > $F <<\'EOF\'\n{GOOD}\nEOF\n{PR} -F "$F"', f"cat <<EOF > n.md\nFix in $HOME\n{GOOD}\nEOF\n{PR} -F n.md",
    f"echo '{GOOD}' > n.md && {PR} -F n.md", f"printf 'Fix\\n\\n%s\\n' '{GOOD}' > n.md && {PR} -F n.md",
    f"echo '{GOOD}' >> bare.md && {PR} -F bare.md", f"cat good.md | {PR} -F -",
    f"L='{GOOD}'; {PR} --body \"Fix\n\n$L\"", f"bash write.sh && {PR} -F bare.md", f"{PR} -b '{GOOD}' && {PR} -b '{FREE}'",
    # another branch
    f"{PR} --head master -b Fix", f"{PR} -H feature/x -b Fix", f"{PR} --head=a:main -b Fix",
    f"git switch -c feature/x && {PR} -b Fix", f"git checkout master && {PR} -b Fix",
    # no pull request is opened
    "gh pr edit 3 --body Fix", "gh pr view 3", "git push -u origin backlog/7-fix", "gh issue create -b Fix", f"{PR} --help",
    f"echo '{PR} -b Fix'", f"echo {PR}", "grep -rn 'gh pr create' .", f"# {PR} -b Fix",
    f"cat > doc.md <<'EOF'\n{PR} --body Fix\nEOF",
    f"git commit -m 'docs: {PR}'", "bash loop.sh", "ls",
    f"git commit -m 'docs: explain URL=$({PR} --fill)'", f"grep -rn '$({PR} --fill)' docs", f"{PR} --dry-run --fill",
    f'gh issue comment 7 --body "use \\$({PR} --fill)"', f"cat > a.md <<'A' && cat > n.md <<'B'\nFix\nA\n{GOOD}\nB\n{PR} -F n.md",
    f"bash -c '{PR} --title \"$1\" --body \"{GOOD}\"' _ x", f'L=\'{GOOD}\'; {PR} -b "\\\\$L"',
    "bash -n open.sh", f"{PR} -h", f"BODY=Fix; BODY+='\n\n{GOOD}'; {PR} --body \"$BODY\"",
    f"cat > n.md <<'PR-BODY'\n{GOOD}\nPR-BODY\n{PR} -F n.md", f"cat > n.md <<'EOF'\nx\n  EOF\n{GOOD}\nEOF\n{PR} -F n.md",
]
NOT_CHECKED = [
    # a program writes or completes the file
    f"sed s/a/b/ bare.md > n.md && {PR} -F n.md", f"python3 gen.py bare.md && {PR} -F bare.md",
    f"python3 - <<'EOF'\nopen('bare.md','a')\nEOF\n{PR} -F bare.md", f"sed -i s/a/b/ bare.md && {PR} -F bare.md",
    f"echo more >> bare.md && {PR} -F bare.md", f"cat bare.md head.md > n.md && {PR} -F n.md",
    f"cp bare.md n.md && {PR} -F n.md", f"tee n.md <<'EOF' >/dev/null\nFix\nEOF\n{PR} -F n.md",
    f"git log > n.md; {PR} -F n.md", f'F=bare.md; sed -i s/a/b/ "$F" && {PR} -F "$F"', "python3 fix.py open.sh && bash open.sh",
    # a pipe, a missing file, something unknown
    f"cat bare.md | {PR} -F -", f"git log | {PR} --body-file -", f"{PR} -F gone.md", f'{PR} -F "$UNSET_Q/n.md"',
    f'{PR} --body "$UNSET_Q"', f'{PR} --body "$(make body)"', f"{PR} --body-file <(make body)",
    f"cat <<EOF > n.md\nFix\n$(cat gone.md)\nEOF\n{PR} -F n.md", f"{PR} -F - <<EOF\nFix\n\nQuality: $UNSET_Q\nEOF",
    f"{PR} -F - <<EOF\n$UNSET_Q\nEOF",
    # shell this hook does not read
    f"{PR} --body $(cat good.md)", f"{PR} --title $(git log -1) --body '{GOOD}'", f"B=$(make body); {PR} --body \"$B\"",
    f"{PR} --body $'Fix\\n\\nMore'", f"{PR} --body $'it\\'s\\n\\n{GOOD}'", f"{PR} -b 'unbalanced",
    f'echo "$({PR} --body "$(cat bare.md)")"', f"BODY=''\nread -r -d '' BODY <<'EOF'\n{GOOD}\nEOF\n{PR} --body \"$BODY\"",
    f'printf -v BODY %s Fix; {PR} --body "$BODY"', f'BODY+=Fix; {PR} --body "$BODY"', "bash release.sh --build",
    f"(cat good.md)>bare.md; {PR} -F bare.md", f"git switch - && {PR} -b Fix",
    # a script that uses its arguments
    f"bash -c '{PR} \"$@\"' _ --body '{GOOD}'", f"bash -c '{PR} \"$@\"' _ --body Fix", f"sh -c '{PR} --body \"$*\"' _ Fix",
    f"bash -c '{PR} --body \"$1\"' _ '{GOOD}'", f"sh -c '{PR} --body \"$1\"' _ Fix",
    f"bash -c 'if [ \"$1\" = --pr ]; then {PR} --fill; fi' _ --build", f"sh -c 'if [ $# = 2 ]; then {PR} --fill; fi' _ --build",
    f"echo 'if [ \"$1\" = --pr ]; then {PR} --fill; fi' > s.sh; bash s.sh --build",
    "bash nested.sh", "./nested.sh", f"bash <<'EOF'\nURL=\"$({PR} --body \"$(cat bare.md)\")\"\nEOF",
    f'cd "$(git rev-parse --show-toplevel)" && {PR} --fill', f'cd "$UNSET_Q" && {PR} -b Fix',
]


def selftest() -> int:
    import subprocess
    import tempfile
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    with tempfile.TemporaryDirectory() as tmp:
        top = Path(tmp).resolve()
        repo, linked, other, plain = top / "app", top / "linked", top / "other", top / "plain"
        for directory in (repo / ".git/worktrees/linked", repo / "src", linked, other / ".git", plain):
            directory.mkdir(parents=True)
        files = {".git/HEAD": "ref: refs/heads/backlog/7-fix\n", ".git/worktrees/linked/HEAD": "ref: refs/heads/backlog/8-x\n",
                 "good.md": f"Fix.\n\n{GOOD}\n", "bare.md": "Fix.\n", "head.md": "Fix.\n", "open.sh": f"{PR} --body Fix\n",
                 "write.sh": f"printf '%s\\n' '{GOOD}' > bare.md\n", "gen.py": "open('bare.md', 'w').write(make())\n",
                 "nested.sh": f'git push\nURL="$({PR} --body "$(cat bare.md)")"\n', "loop.sh": "bash loop.sh\n",
                 "release.sh": f'if [ "$1" = "--pr" ]; then {PR} --fill; fi\n',
                 "noted.sh": f"true  # it's fine\n{PR} -b Fix\n"}
        for name, content in files.items():
            (repo / name).write_text(content, encoding="utf-8")
        (linked / ".git").write_text(f"gitdir: {repo}/.git/worktrees/linked\n", encoding="utf-8")
        (other / ".git/HEAD").write_text("ref: refs/heads/master\n", encoding="utf-8")

        def payload(command, cwd=repo, tool="Bash"):
            return {"tool_name": tool, "cwd": str(cwd), "tool_input": {"command": command}}

        def run(command, mode="", cwd=repo, tool="Bash", **extra):
            got = evaluate(payload(command, cwd, tool), mode=mode, **extra)
            return got["hookSpecificOutput"].get("permissionDecision", "note") if got else None

        def expect(kind, command, cwd=repo):
            label = {"deny": "denied", None: "silent", "note": "not checked"}[kind]
            check(f"{label}: {command!r}".replace(str(top), "<tmp>"), run(command, cwd=cwd) == kind)

        for kind, commands in (("deny", DENIED), (None, SILENT), ("note", NOT_CHECKED)):
            for command in commands:
                expect(kind, command)
        pr = f"{PR} -b Fix"
        for kind, command, cwd in [
                (None, pr, other), (None, pr, plain), ("deny", pr, repo / "src"), ("deny", pr, linked),
                ("deny", f"cd {repo} && {pr}", plain), (None, f"cd {other} && {pr}", repo),
                (None, f"(cd {other}) ; cd {plain} && {pr}", repo), ("deny", f"(cd {other} && ls) && {pr}", repo),
                ("deny", f"git switch -c backlog/9-y && {pr}", other), ("deny", f"git switch backlog/9-y; {pr}", other),
                ("deny", f"git checkout -q -b backlog/9-y origin/master && {pr}", other),
                ("deny", f"git checkout --track origin/backlog/9-x && {pr}", other), (None, f"pushd {other} && {pr}", repo),
                (None, f"git switch -t origin/feature/x && {pr}", repo),
                ("deny", f'git switch -c "backlog/$n" && {pr}', other), ("deny", f"{PR} --head backlog/9-y -b Fix", plain),
                ("note", f"{PR} --head backlog/9-y --body $'it\\'s'", other),
                (None, f"git switch -c feature/x && cd \"$UNSET_Q\" && {pr}", repo),
                (None, f"git worktree add -b backlog/9-y ../wt && cd ../wt && {pr}", other),
                # the folders of pushd, and `cd -` among them
                ("deny", f"pushd {other} && popd && {pr}", repo),
                ("deny", f"pushd {other} && pushd {plain} && popd && popd && {pr}", repo),
                ("deny", f"pushd {other}; pushd {plain}; pushd {linked}; popd; popd; popd; {pr}", repo),
                (None, f"pushd {other}; pushd {plain}; pushd {linked}; popd; popd; {pr}", repo),
                ("deny", f"pushd {other} >/dev/null; cd {plain}; git pull; popd >/dev/null; {pr}", repo),
                ("deny", f"popd; {pr}", repo), (None, f"popd; {pr}", other), ("deny", f"pushd {other}; popd; popd; {pr}", repo),
                ("deny", f"pushd {other}; cd -; {pr}", repo), (None, f"pushd {other}; popd; cd -; {pr}", repo),
                (None, f"cd {other}; pushd {plain}; cd -; {pr}", repo),
                ("deny", f"cd {other}; pushd {plain}; cd -; popd; cd {repo}; {pr}", repo),
                ("deny", f"pushd {other}; pushd; {pr}", repo), (None, f"pushd {other}; pushd; pushd; {pr}", repo),
                ("deny", f"(pushd {other}); popd; {pr}", repo), ("deny", f"pushd {other}; (pushd {plain}); popd; {pr}", repo),
                ("note", f"pushd {other}; pushd {plain}; popd +1; {pr}", repo),
                ("note", f"pushd {other}; popd +1; popd; {pr}", repo),
                ("note", f"pushd {other}; pushd +1; {pr}", repo),
        ]:
            expect(kind, command, cwd)

        check("inform mode never denies, and informs", run(pr, MODE_INFORM) == "note")
        check("the prefix waives the command", run(f"{MODE_ENV}={MODE_INFORM} {pr}") == "note")
        check("a misspelt mode still denies", run(pr, "informar") == "deny")
        check("another tool is ignored", run(pr, tool="Write") is None)
        broken = top / "broken.py"
        broken.write_text("raise SystemExit(", encoding="utf-8")
        for path in (top / "gone.py", broken):
            check(f"{path.name} as the gate: not checked", run(pr, gate_path=path) == "note")
        message = evaluate(payload(f"{PR} -F gone.md"), mode="")["systemMessage"]
        check("the message names what could not be read", message == unchecked("could not read whole: gone.md"))
        reason = evaluate(payload(pr), mode="")["hookSpecificOutput"]["permissionDecisionReason"]
        check("the reason carries the problem, the exits and the waiver sentence", all(part in reason for part in (
            'there is no "Quality:" line', "references/quality-gate.md", FREE, f"{MODE_ENV}={MODE_INFORM}",
            "for a mistake of this hook, only after the person's yes", "returns this message to its caller")))

        def entry(stdin):
            return subprocess.run([sys.executable, str(HERE)], input=stdin, text=True, capture_output=True,
                                  env={**os.environ, MODE_ENV: ""}, check=False)

        done = entry(json.dumps(payload(pr)))
        check("the real entry denies through stdin and stdout",
              done.returncode == 0 and '"permissionDecision": "deny"' in done.stdout)
        for raw in ("[]", '"x"', "", "null", "{bad"):
            done = entry(raw)
            check(f"malformed payload is ignored: {raw!r}", (done.returncode, done.stdout, done.stderr) == (0, "", ""))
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
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0
    result = evaluate(payload) if isinstance(payload, dict) else None
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
