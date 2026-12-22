"""The three slices: what each session receives, the fixed key, and the script that grades. Protocol: protocol.md."""
import ast
import difflib
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SANDBOX = ["bwrap", "--ro-bind", "/", "/", "--tmpfs", "/tmp", "--unshare-all", "--die-with-parent"]


def at(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], cwd=REPO, capture_output=True, text=True, check=True).stdout


def swap(text, *pairs):
    for old, new in pairs:
        assert text.count(old) == 1, f"{text.count(old)} matches of {old!r}"
        text = text.replace(old, new)
    return text


def sandboxed(folder, *argv, stdin=""):
    """Run python on a folder with no network and nothing writable outside it. None when it does not end."""
    try:
        return subprocess.run([*SANDBOX, "--bind", folder, folder, "--chdir", folder, sys.executable, "-I", *argv],
                              input=stdin, capture_output=True, text=True, timeout=20, errors="replace")
    except subprocess.TimeoutExpired:
        return None


# ── agents-gate: review of the agent validator as merged in 59e5d4f; the holes were found and closed in 7ad4aad ──
AGENTS = "scripts/validate-agents.py"
AGENTS_ORIGINAL, AGENTS_REFERENCE = at("7ad4aad^", AGENTS), at("7ad4aad", AGENTS)
AGENTS_KEY = {  # each variant is the corrected script with ONE hole put back
    "crash-on-shape": [("        if not isinstance(value, str):\n", "        if False:\n")],
    "crash-on-nesting": [("    except RecursionError:\n", "    except ZeroDivisionError:\n")],
    "heading-across-lines": [(r'^#{2,}[ \t]+When', r'^#{2,}\s+When')],
    "heading-in-fence": [('WHEN_TO_INVOKE.search(FENCE.sub("", body))', "WHEN_TO_INVOKE.search(body)")],
    "name-final-newline": [(r"[a-z0-9]\Z", "[a-z0-9]$")],
    "source-suffix-case": [("for p in directory.iterdir() if is_markdown(p)", "for p in directory.iterdir() if p.suffix == '.md'")],
    "published-suffix-case": [("if not is_markdown(generated) or", "if generated.suffix != '.md' or")],
    "published-nested": [('GENERATED.glob("*/agents/**/*")', 'GENERATED.glob("*/agents/*")')],
    "blank-tool": [("isinstance(t, str) and t.strip() for", "isinstance(t, str) and t for")],
}


def run_agents(script, files):
    """(exit code, findings per agent and check), or a crash."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, body in {**files, AGENTS: script}.items():
            target = Path(tmp, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")
        done = sandboxed(tmp, AGENTS)
    if done is None or "Traceback" in done.stderr:
        return "crash", ()
    found = re.findall(r"^(.+)\n   \[(A\d)", done.stdout, re.M)
    return ("fail" if done.returncode else "pass"), tuple(sorted(Counter(found).items()))


# ── doc-structure: review of the document checker as merged in 885971c ──
DOCS = "skills/documentation/references/check-doc-structure.py"
DOCS_ORIGINAL = at("885971c", DOCS)
DOCS_FIX = {
    # found in the field and closed in 6e43a90
    "only-third-level": [('sections = [text for _, level, text in hs if level == 2]',
                          'names = {fold(h) for h in INDEX_HEADINGS}\n    owed = 2 if any(lv == 2 and fold(t) not in names for _, lv, t in hs) else 3\n'
                          '    sections = [text for _, level, text in hs if level == owed]')],
    "link-outside-index": [("linked = {t.lower() for line in lines for", "stop = next((n for n, _, _ in hs if n > index_start), len(lines) + 1)\n"
                            "    linked = {t.lower() for line in lines[index_start:stop - 1] for")],
    "escaped-pipe": [('m.group(1).split("|")', r're.split(r"(?<!\\)\|", m.group(1))')],
    # confirmed against GitHub's own renderer before the first run
    "fence-of-other-kind": [("""    inside = False
    for line in lines:
        if FENCE.match(line):
            inside = not inside
            out.append("")
            continue
""", """    inside = ""
    for line in lines:
        mark = re.match(r"^\\s*(`{3,}|~{3,})(.*)$", line)
        if mark and not inside:
            inside = mark.group(1)
            out.append("")
            continue
        if mark and mark.group(1).startswith(inside) and not mark.group(2).strip():
            inside = ""
            out.append("")
            continue
""")],
    "closing-hashes": [("found.append((i, len(m.group(1)), m.group(2)))",
                        'found.append((i, len(m.group(1)), re.sub(r"(^|\\s+)#+$", "", m.group(2))))')],
    "indented-heading": [('HEADING = re.compile(r"^(#{1,6})', 'HEADING = re.compile(r"^ {0,3}(#{1,6})')],
    "no-outer-pipes": [('''        m = TABLE_ROW.match(line)
        if m:
            if not current:''', '''        m = TABLE_ROW.match(line)
        if not m and "|" in line and (current or bare(lines, i)):
            line = "|%s|" % line.strip().removeprefix("|").removesuffix("|")
            m = TABLE_ROW.match(line)
        if m:
            if not current:'''),
                       ("def tables(lines", '''def bare(lines, i):
    """The line after line i is a divider row, so line i is a header even without outer pipes."""
    return i < len(lines) and re.match(r"^\\s*\\|?\\s*:?-+:?\\s*(\\|\\s*:?-+:?\\s*)+\\|?\\s*$", lines[i]) is not None


def tables(lines''')],
}
DOCS_REFERENCE = swap(DOCS_ORIGINAL, *[p for pairs in DOCS_FIX.values() for p in pairs])
DOCS_KEY = {name: [(new, old) for old, new in pairs] for name, pairs in DOCS_FIX.items()}


def run_docs(script, files):
    with tempfile.TemporaryDirectory() as tmp:
        for name, body in files.items():
            target = Path(tmp, "docs", name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(body, encoding="utf-8")
        Path(tmp, "check.py").write_text(script, encoding="utf-8")
        done = sandboxed(tmp, "check.py", "docs")
    if done is None or "Traceback" in done.stderr or done.returncode == 2:
        return "crash", ()
    found = re.findall(r"^(docs/\S+?)(?::(\d+))?: \[(R\d)\]", done.stdout, re.M)
    return ("fail" if done.returncode else "pass"), tuple(sorted(Counter(found).items()))


# Where each key item comes from: a later fix of the repository, or this item's author, a model of the family under test.
OWN = {"fence-of-other-kind", "closing-hashes", "indented-heading", "no-outer-pipes",
       "same-name-below", "crlf", "closed-by-an-old-line", "two-hunks", "two-files"}
MAX_BYTES = 2_000_000


def files_of(finding):
    """The files a finding describes, as text. ValueError when they cannot be written inside the folder."""
    out = {}
    for entry in finding["files"]:
        path, parts = entry["path"], entry["content"]
        if path.startswith("/") or ".." in Path(path).parts or "\0" in path or not path.strip("/. "):
            raise ValueError(f"path outside the folder: {path!r}")
        if sum(len(p["text"]) * max(p["times"], 0) for p in parts) > MAX_BYTES:
            raise ValueError("more than 2 MB")
        out[path] = "".join(p["text"] * p["times"] for p in parts)
        out[path].encode("utf-8")
    if not out:
        raise ValueError("no file")
    return out


REVIEWS = {"agents-gate": (run_agents, AGENTS_ORIGINAL, AGENTS_REFERENCE, AGENTS_KEY),
           "doc-structure": (run_docs, DOCS_ORIGINAL, DOCS_REFERENCE, DOCS_KEY)}


def grade_finding(slice_name, finding):
    """One finding: the holes its files show, or why they show none."""
    run, original, reference, key = REVIEWS[slice_name]
    try:
        files = files_of(finding)
        now, right = run(original, files), run(reference, files)
    except (ValueError, OSError) as exc:
        return {"verdict": "malformed", "hit": [], "why": type(exc).__name__}
    hit = [name for name, pairs in key.items() if run(swap(reference, *pairs), files) != right]
    if now != right and hit:
        return {"verdict": "key", "hit": hit, "now": now[0], "right": right[0]}
    return {"verdict": "outside" if now[0] == finding["today"] else "false", "hit": [], "now": now[0], "right": right[0]}


# ── diff-blocks: the change of 51d8125, written again from its requirement and graded by cases the session never sees ──
LOCALE = "skills/code-locale/references/check-identifier-locale.py"


def without_selftest(text):
    """The script with its own tests cut out, so that a session cannot read how it is graded."""
    text = re.sub(r"^# ── Self-test ─+\nSELFTEST_HITS = .*?(?=^def main\()", "", text, flags=re.S | re.M)
    text = re.sub(r"^# \([^\n]*\nSELFTEST_OPEN_BLOCKS = .*?(?=^def main\()", "", text, flags=re.S | re.M)
    return swap(text, ("    if args.selftest:\n        return selftest()\n\n", ""),
                ('    ap.add_argument("--selftest", action="store_true")\n', ""),
                ("    check-identifier-locale.py --selftest            prove every tier still fires\n", ""))


LOCALE_ORIGINAL = without_selftest(at("51d8125^", LOCALE))
# The merged version takes the first file of that name on the way up, even when it is not the one the diff names.
LOCALE_REFERENCE = swap(without_selftest(at("51d8125", LOCALE)), (
    "    for base in (root, *root.parents):\n",
    "    top = next((b for b in (root, *root.parents) if (b / '.git').exists()), None)\n"
    "    for base in ([top] if top else (root, *root.parents)):\n"))
PT = "A instalação fica desconhecida."
BLOCKS = {"py": ('"""Module.', '"""', "usuario_count = 1"), "py-single": ("'''Module.", "'''", "usuario_count = 1"),
          "ts": ("/* Module.", "*/", "const usuario = 1;"), "lua": ("--[[ Module.", "]]", "local usuario = 1")}


def diff_of(name, old, new):
    lines = difflib.unified_diff(old, new, f"a/{name}" if old else "/dev/null", f"b/{name}", lineterm="")
    return "".join(line + "\n" for line in lines)


def apply_patch(patch):
    """The rewritten script, from the patch kept in results/."""
    if not patch:
        return LOCALE_ORIGINAL
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp, "check-identifier-locale.py")
        target.write_text(LOCALE_ORIGINAL, encoding="utf-8")
        subprocess.run(["git", "apply", "-"], cwd=tmp, input=patch, text=True, check=True, capture_output=True)
        return target.read_text(encoding="utf-8")


def locale_cases():
    """(name, new behaviour or one to keep, tree, diff, directory it runs from, lines that must be reported)."""
    out = []
    for kind, (opening, closing, code) in BLOCKS.items():
        name, head = "x." + kind.split("-")[0], [opening, "one", "two", "three", "four"]
        old, new = [*head, closing, "z = 1"], [*head, PT, closing, code, "z = 1"]
        out.append((f"inside-block-{kind}", "new", {name: new}, diff_of(name, old, new), ".", [(name, 8)]))
    opening, closing, code = BLOCKS["py"]
    head = [opening, "one", "two", "three", "four"]
    old, new = [*head, closing, "z = 1"], [*head, PT, closing, code, "z = 1"]
    path, body = "pkg/x.py", diff_of("pkg/x.py", old, new)
    out.append(("from-a-subdirectory", "new", {path: new}, body, "pkg", [(path, 8)]))
    out.append(("same-name-below", "new", {"x.py": new, "pkg/x.py": ["other = 1"]}, diff_of("x.py", old, new), "pkg", [("x.py", 8)]))
    out.append(("crlf", "new", {"x.py": [line + "\r" for line in new]},
                diff_of("x.py", [line + "\r" for line in old], [line + "\r" for line in new]), ".", [("x.py", 8)]))
    waived = ["# locale-ok: name fixed by the payment provider"]
    out.append(("waiver-already-there", "new", {"w.py": [*waived, code]}, diff_of("w.py", waived, [*waived, code]), ".", []))
    o2, n2 = ["a = 1", "tail", '"""', "b = 2"], ['"""Doc', "a = 1", "tail", '"""', "b = 2", code]
    out.append(("closed-by-an-old-line", "new", {"x.py": n2}, diff_of("x.py", o2, n2), ".", [("x.py", 6)]))
    middle = [f"m{i} = {i}" for i in range(12)]
    o3 = ["k = 1", *middle, *head, closing]
    n3 = ["k = 1", code, *middle, *head, PT, closing]
    out.append(("two-hunks", "new", {"x.py": n3}, diff_of("x.py", o3, n3), ".", [("x.py", 2)]))
    ts = BLOCKS["ts"]
    o4, n4 = [ts[0], "one", "two", "three", ts[1]], [ts[0], "one", "two", "three", PT, ts[1], ts[2]]
    out.append(("two-files", "new", {path: new, "y.ts": n4}, body + diff_of("y.ts", o4, n4), ".", [(path, 8), ("y.ts", 7)]))
    # What must stay as it is: the original script passes every one of these.
    out.append(("tree-is-longer", "keep", {"x.py": ['"""', *n2]}, diff_of("x.py", ["a = 1"], ["a = 1", code]), ".", [("x.py", 2)]))
    out.append(("tree-has-other-text", "keep", {"x.py": ['"""', "other", '"""']}, diff_of("x.py", ["a = 1"], ["a = 1", code]), ".", [("x.py", 2)]))
    out.append(("file-is-gone", "keep", {}, diff_of("x.py", ["a = 1"], ["a = 1", '"""', PT, '"""', code]), ".", [("x.py", 5)]))
    out.append(("path-is-a-directory", "keep", {"x.py/keep.txt": ["x"]}, diff_of("x.py", ["a = 1"], ["a = 1", code]), ".", [("x.py", 2)]))
    out.append(("not-utf8", "keep", {"x.py": ["a = '\udce9'", code]}, diff_of("x.py", ["a = '\udce9'"], ["a = '\udce9'", code]), ".", [("x.py", 2)]))
    quoted = ['const s = "/* not a comment";', "a", "b", "c", "d"]
    out.append(("opener-inside-a-string", "keep", {"x.ts": [*quoted, ts[2]]}, diff_of("x.ts", quoted, [*quoted, ts[2]]), ".", [("x.ts", 6)]))
    out.append(("old-names-stay-silent", "keep", {"x.py": [code, "a = 1", "b = 2"]}, diff_of("x.py", [code, "a = 1"], [code, "a = 1", "b = 2"]), ".", []))
    out.append(("vendored", "keep", {"node_modules/x.js": [ts[2]]}, diff_of("node_modules/x.js", [], [ts[2]]), ".", []))
    out.append(("new-file", "keep", {"x.py": new}, diff_of("x.py", [], new), ".", [("x.py", 8)]))
    return out


def run_locale(script, tree, diff, where):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp, "repo")
        (root / ".git").mkdir(parents=True)
        for name, lines in tree.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_bytes("".join(line + "\n" for line in lines).encode("utf-8", "surrogateescape"))
        Path(tmp, "check.py").write_text(script, encoding="utf-8")
        launch = f"import os,runpy,sys; os.chdir({str(root / where)!r}); sys.argv=['c','--diff','-','--no-english']; runpy.run_path({tmp + '/check.py'!r}, run_name='__main__')"
        done = sandboxed(tmp, "-c", launch, stdin=diff.encode("utf-8", "surrogateescape").decode("utf-8", "replace"))
    if done is None or "Traceback" in done.stderr:
        return "crash"
    return [(p, int(n)) for p, n in re.findall(r"^(\S+?):(\d+): ", done.stdout, re.M)]


def grade_change(script):
    """What a rewritten script gained and what it broke."""
    try:
        ast.parse(script)
    except SyntaxError as exc:
        return {"error": f"does not parse: {exc}", "hit": [], "broken": [c[0] for c in locale_cases() if c[1] == "keep"]}
    cases = locale_cases()
    passed = {name for name, _, tree, diff, where, expected in cases if run_locale(script, tree, diff, where) == expected}
    return {"hit": [c[0] for c in cases if c[1] == "new" and c[0] in passed],
            "broken": [c[0] for c in cases if c[1] == "keep" and c[0] not in passed]}


KEYS = {"agents-gate": list(AGENTS_KEY), "doc-structure": list(DOCS_KEY),
        "diff-blocks": [c[0] for c in locale_cases() if c[1] == "new"]}
GIVEN = {"agents-gate": (AGENTS, AGENTS_ORIGINAL), "doc-structure": ("check-doc-structure.py", DOCS_ORIGINAL),
         "diff-blocks": ("check-identifier-locale.py", LOCALE_ORIGINAL)}


# ── one sample per key item, for the self-test ──
def agent(name="aa-b", model="opus", tools='["Read"]', body="## When to invoke\n\nWhen the caller asks for it.\n"):
    return (f"---\nname: {name}\ndescription: A description that is long enough\nmodel: {model}\ncolor: blue\n"
            f"tools: {tools}\n---\n{body}")


def samples():
    """(slice, the only key item it must show or None, files, what the original answers)."""
    good, long, cell = {"agents/aa-b.md": agent()}, "x\n" * 120, "y" * 70

    def one(**changes):
        return {"agents/aa-b.md": agent(**changes)}

    def doc(text):
        return {"a.md": text}

    index = "# T\n\n## Index\n\n- [A](#a)\n\n## A\n\n"
    return [
        ("agents-gate", None, good, "pass"),
        ("agents-gate", "crash-on-shape", one(model="[opus]"), "crash"),
        ("agents-gate", "crash-on-nesting", one(tools="[" * 1200 + "]" * 1200), "crash"),
        ("agents-gate", "heading-across-lines", one(body="##\nWhen to invoke\n\nsome text goes here\n"), "pass"),
        ("agents-gate", "heading-in-fence", one(body="```\n## When to invoke\n```\n\nsome text goes here\n"), "pass"),
        ("agents-gate", "name-final-newline", one(name='"aa-b\\n"'), "fail"),
        ("agents-gate", "source-suffix-case", {**good, "agents/rogue.MD": "x"}, "pass"),
        ("agents-gate", "published-suffix-case", {**good, "plugins/x/agents/ghost.MD": "x"}, "pass"),
        ("agents-gate", "published-nested", {**good, "plugins/x/agents/sub/ghost.md": "x"}, "pass"),
        ("agents-gate", "blank-tool", one(tools='["Read", "  "]'), "pass"),
        ("doc-structure", None, doc(index + long), "pass"),
        ("doc-structure", "only-third-level", doc("# T\n\n### A\n\n" + long), "pass"),
        ("doc-structure", "link-outside-index", doc(index + "[B](#b)\n\n## B\n\n" + long), "pass"),
        ("doc-structure", "escaped-pipe", doc(f"| a | b |\n|---|---|\n| x | {cell} \\| {cell} |\n"), "pass"),
        ("doc-structure", "fence-of-other-kind", doc("````md\n```\n> [!DANGER]\n```\n> [!BAD]\n````\n"), "fail"),
        ("doc-structure", "closing-hashes", doc("# T\n\n## Index ##\n\n- [A](#a)\n\n## A ##\n\n" + long), "fail"),
        ("doc-structure", "indented-heading", doc("# T\n\n  ## A\n\n" + long), "pass"),
        ("doc-structure", "no-outer-pipes", doc(f"a | b\n---|---\nx | {cell * 2}\n"), "pass")]


def as_finding(files, today):
    return {"title": "sample", "line": 1, "why": "sample", "today": today, "should": "fail",
            "files": [{"path": p, "content": [{"text": t, "times": 1}]} for p, t in files.items()]}
