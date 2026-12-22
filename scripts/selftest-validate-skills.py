"""Adversarial self-test: inject one known defect per check into a copy of the catalog
and assert the validator fires. A checker that never fails is not a checker.

Each entry is  label: (relpath, mutate, expect)  — `expect` is the check name the validator must
print for that label, plus an optional fragment its finding must carry. It exists because one
check can own more than one defect class (C8 has five headings) and a dict cannot repeat a key."""
import filecmp, shutil, subprocess, sys, tempfile, pathlib, re, os

SRC = pathlib.Path(__file__).resolve().parent.parent
VAL = str(SRC / "scripts" / "validate-skills.py")

MUTATIONS = {
 "C1 missing path": ("skills/fivem-lua/SKILL.md",
     lambda s: s + "\n\nSee `references/this-file-does-not-exist.md` for details.\n"),
 "C2 unknown skill": ("skills/fivem-lua/SKILL.md",
     lambda s: s + "\n\n- `fivem-teleport` — use this skill for teleport logic.\n"),
 "C3 bash syntax": ("skills/assettoserver-ops/SKILL.md",
     lambda s: s + "\n```bash\nif true then echo broken\n```\n"),
 "C3 yaml parse": ("skills/helm-migration/SKILL.md",
     lambda s: s + "\n```yaml\nfoo: [1, 2\n  bar: : baz\n```\n"),
 "C3 json parse": ("skills/claude-statusline/SKILL.md",
     lambda s: s + '\n```json\n{"a": 1,,}\n```\n'),
 "C3 python syntax": ("skills/python-rest-api/SKILL.md",
     lambda s: s + "\n```python\ndef broken(:\n    pass\n```\n"),
 "C3 lua syntax": ("skills/fivem-lua/SKILL.md",
     lambda s: s + "\n```lua\nlocal x = = 1\n```\n"),
 "C4 desc vs body": ("skills/conventional-commit/SKILL.md",
     lambda s: s.replace("description: >-", "description: >-\n  ALWAYS creates all three tiers.", 1)
                .replace("\n## ", "\n## Rules\n\nDo not create documents that don't apply.\n\n## ", 1)),
 # C5 owns three defect classes since issue #131 (2026-09-05). (a) The block stripped from a
 # code-heavy skill: nothing else in fivem-lua reads as a pin, so the literal is what fires.
 "C5 no version pin": ("skills/fivem-lua/SKILL.md",
     lambda s: s.replace("**Verified against**", "**Checked with**", 1),
     ("C5 no version pin", "neither")),
 # (b) The loose form that passed for months: strip the literal and leave "Probed on CLI 1.6.0"
 # where it is — the old regex accepted it as a pin, this one must not.
 "C5 no version pin (loose mention)": ("skills/openspec/SKILL.md",
     lambda s: s.replace("**Verified against**", "**Checked with**", 1),
     ("C5 no version pin", "mentioned in passing is not a pin")),
 # (c) The declaration on a skill whose 70+ fenced bash lines drive kubectl: the exit exists for
 # process skills, and k8s-tune-resources carries no deferral phrase. (The r3f skills keep their code
 # under references/, so their SKILL.md has zero fenced lines and would stay silent here by design.)
 "C5 no version pin (declaration on code-heavy API skill)": ("skills/k8s-tune-resources/SKILL.md",
     lambda s: s.replace("**Verified against**: `kubectl v1.36.1`",
                         "**Not version-bound**: this skill does not depend on a tool version — `kubectl v1.36.1`", 1),
     ("C5 no version pin", "declared not version-bound")),
 # (d) The dated block with its date removed (issue #153): the literal stays, so only the date rule
 # fires. observability's file carries exactly one ISO date, inside the block — fivem-lua was the
 # first target and stayed silent because its block also dates the citizenfx commits it names.
 "C5 no version pin (undated block)": ("skills/observability/SKILL.md",
     lambda s: re.sub(r"(?<=Probed on )\d{4}-\d\d-\d\d", "the day the skill landed", s, count=1),
     ("C5 no version pin", "carries no date")),
 # (e) A dated block whose date is not the probe's (issue #157): the ISO date stays, the literal goes.
 "C5 no version pin (date but no Probed on)": ("skills/observability/SKILL.md",
     lambda s: re.sub(r"Probed on \d{4}-\d\d-\d\d", "Dated 2026-08-06", s, count=1),
     ("C5 no version pin", "names no")),
 # (f) Issue #165: the date's VALUE, one mutation per rule. observability carries exactly one probe
 # date, so each replacement leaves the literal in place and only the plausibility rule fires.
 "C5 implausible probe date (not a calendar date)": ("skills/observability/SKILL.md",
     lambda s: re.sub(r"Probed on \d{4}-\d\d-\d\d", "Probed on 2026-13-45", s, count=1),
     ("C5 implausible probe date", "is not a calendar date")),
 "C5 implausible probe date (future)": ("skills/observability/SKILL.md",
     lambda s: re.sub(r"Probed on \d{4}-\d\d-\d\d", "Probed on 2099-01-01", s, count=1),
     ("C5 implausible probe date", "is in the future")),
 "C5 implausible probe date (predates the repository)": ("skills/observability/SKILL.md",
     lambda s: re.sub(r"Probed on \d{4}-\d\d-\d\d", "Probed on 2020-01-01", s, count=1),
     ("C5 implausible probe date", "predates the repository")),
 "C6 wrong tag": ("skills/r3f-materials/SKILL.md",
     lambda s: s + "\n```tsx\nvarying vec2 vUv;\nvoid main() {}\n```\n"),
 "C7 orphan wrapper": (None, None),
 "C8 meta section": ("skills/openspec/SKILL.md",
     lambda s: s + "\n## Trigger Test Cases\n\nShould trigger on:\n- \"do the thing\"\n"),
 # The heading that escaped C8 for months: same content as the description, read after routing.
 "C8 meta section (when-to-use heading)": ("skills/openspec/SKILL.md",
     lambda s: s + "\n## When to use this skill\n\nUse when the user asks for a proposal.\n",
     ("C8 meta section", "When to use this skill")),
 # Valid Python so C3 stays silent. The dict *value* 'endereco' is a string literal and must NOT
 # be flagged — this mutation therefore also asserts that literal stripping still works.
 "C9 identifier locale": ("skills/python-rest-api/SKILL.md",
     lambda s: s + "\n```python\ndef criar_pedido(id_usuario):\n"
                   "    return {'x': 'endereco'}\n```\n"),
 # 1100 characters of PARSED value on top of a short description: the folded scalar keeps the
 # indentation out of the count, so the padding is what the reference validator would measure too.
 "C10 frontmatter limits": ("skills/r3f-geometry/SKILL.md",
     lambda s: s.replace("description: >-", "description: >-\n  " + "Use when the user says so. " * 44, 1),
     ("C10 frontmatter limits", "description is")),
 # Nesting, not size: 500 nested flow sequences are about 1 KB, and PyYAML answers with a
 # RecursionError, which is NOT a subclass of YAMLError — so the handler beside it did not catch it
 # and the whole run ended by traceback. Same defect, same construct and same input as
 # scripts/validate-agents.py; fixed and pinned in both in the same change (issue #225, finding 4).
 "C10 frontmatter limits (nesting exhausts the parser)": ("skills/r3f-geometry/SKILL.md",
     lambda s: s.replace("license: MIT", "license: MIT\nprobe: " + "[" * 500 + "]" * 500, 1),
     ("C10 frontmatter limits", "nesting exhausts")),
 # A value the parser recognises and cannot build raises a plain ValueError, which neither handler
 # named (issue #432). Two checks parse this block, C10 and C13, and the run dies in the second when
 # only the first is fixed, so this one case holds both.
 "C10 frontmatter limits (value the parser cannot build)": ("skills/r3f-geometry/SKILL.md",
     lambda s: re.sub(r"description: >-\n(?:  .*\n)+", "description: 2024-13-45\n", s, count=1),
     ("C10 frontmatter limits", "ValueError: month must be in 1..12")),
 # A reference file nobody links. The path does not exist in the catalog, so the loop below starts
 # from an empty string — this is the one mutation that CREATES a file instead of editing one.
 "C11 orphan reference": ("skills/r3f-geometry/references/orphan-probe.md",
     lambda s: "# Orphan probe\n\nNo SKILL.md and no reachable reference links this file.\n",
     ("C11 orphan reference", "orphan-probe.md")),
 # The form that shipped in six skills (issue #117): a sibling's reference path without `skills/`.
 # C1 stays silent on it by design (it only judges `references/` and `skills/` prefixes), which is
 # exactly why C12 exists.
 "C12 out-of-skill path": ("skills/fivem-lua/SKILL.md",
     lambda s: s + "\n\nThe track lives in `bug-hunter/references/track-fivem-lua.md`.\n",
     ("C12 out-of-skill path", "bug-hunter/references/track-fivem-lua.md")),
 # The same defect planted in a NESTED reference file: the per-reference loop once walked only
 # references/*.md at depth 1, and the 19 files under svg-animation/references/{objects,regimes}/
 # were judged by no path check. The fragment is the nested label, so a loop that goes back to a
 # non-recursive glob is caught even if some other file trips C12.
 "C12 out-of-skill path (nested reference)": ("skills/svg-animation/references/regimes/mechanism-linkage.md",
     lambda s: s + "\n\nThe probe lives in `research/svg-animation/probe.md`.\n",
     ("C12 out-of-skill path", "svg-animation/regimes/mechanism-linkage.md")),
 # Rule (c) in its inline form: a `..` traversal in backticks that leaves the skill. Once judged only
 # as a link target; C1 never judges `..` inline paths, so nothing else fires on it.
 "C12 out-of-skill path (inline traversal)": ("skills/r3f-geometry/SKILL.md",
     lambda s: s + "\n\nThe bindings live in `../r3f-physics/references/rapier.md`.\n",
     ("C12 out-of-skill path", "inline -> ../r3f-physics/references/rapier.md: resolves outside skills/r3f-geometry/")),
 # A description with a trigger and nothing else: no "Do NOT use", no redirect naming a sibling.
 "C13 anti-trigger clause": ("skills/r3f-physics/SKILL.md",
     lambda s: re.sub(r"description: >-\n(?:  .*\n)+",
                      "description: >-\n  React Three Fiber physics. Use when adding physics simulation.\n", s, count=1),
     ("C13 anti-trigger clause", "names no boundary")),
}

# Cases that plant more than one thing, or that must stay silent (issue #443):
#   label: ({relpath: what to plant}, (one fragment per finding, in any order))
# What to plant: bytes are appended to the file, which is created when missing; a string is the target of a
# link; a function maps the old bytes to the new ones; DIRECTORY is a directory. A finding is compared as
# `<skill> [<check>] <message>`, and the findings must be EXACTLY the listed ones: an empty tuple asserts
# silence, a repeated finding fails, and so does a run that ended by traceback.
DIRECTORY = None
SKILL = "skills/openspec/SKILL.md"
GEOMETRY = "skills/r3f-geometry/references/"
PLUGINS = "plugins/testing/skills/"                  # a tree the validator reads only through a link
# One defect of this script's own checks and one of the checker it starts in another process: both have to
# be reported while another file is unreadable. Without them "the others are still checked" is unproved. The
# second is in the last page of the walk, and in references/, so a C9 that gets fewer pages misses it.
PORTUGUESE = b"\n```python\ndef criar_pedido(order_id):\n    return order_id\n```\n"
NEIGHBOURS = {"skills/ui-design/SKILL.md": b"\n## Usage\n",
              "skills/verify-before-claiming/references/research-ladder.md": PORTUGUESE}
NEIGHBOURS_FOUND = ("ui-design [C8 meta section] `## Usage`",
                    "verify-before-claiming/research-ladder.md [C9 identifier locale] line 1")
NOT_UTF8 = "UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe7"


def heading(text: bytes, *found: str) -> tuple:
    return {SKILL: b"\n" + text + b"\n"}, tuple(f"openspec [C8 meta section] `{f}`" for f in found)


CASES = {
 "C8 heading indented by one space": heading(b" ## Usage", "## Usage"),
 "C8 heading indented by three spaces": heading(b"   ## Usage", "## Usage"),
 "C8 heading with closing hashes": heading(b"## Usage ##", "## Usage ##"),
 "C8 heading with more closing hashes and spaces": heading(b"## Usage  ### ", "## Usage  ###"),
 "C8 heading with one closing hash after a tab": heading(b"## Usage\t#", "## Usage\t#"),
 "C8 heading with a tab after the hashes": heading(b"##\tUsage", "##\tUsage"),
 "C8 heading with two spaces after the hashes": heading(b"##  Usage", "##  Usage"),
 "C8 heading with two spaces between its words": heading(b"## How  to Use", "## How  to Use"),
 "C8 heading followed by a no-break space": heading(b"## Usage\xc2\xa0", "## Usage"),
 "C8 silent: indented by four spaces is code": heading(b"    ## Usage"),
 "C8 silent: indented by a tab is code": heading(b"\t## Usage"),
 "C8 silent: hashes glued to the word are text": heading(b"## Usage##"),
 "C8 silent: a second closing run is text": heading(b"## Usage # #"),
 "C8 silent: a no-break space after the hashes makes them text": heading(b"## Usage ##\xc2\xa0"),
 "C8 silent: no space after the hashes": heading(b"##Usage"),
 "C8 silent: one hash is another heading": heading(b"# Usage"),
 "C8 silent: three hashes are another heading": heading(b"### Usage"),
 "C8 silent: hashes alone on the line above the word": heading(b"##\nUsage"),
 "C8 silent: the text is in the frontmatter": (
     {SKILL: lambda old: old.replace(b"\nmetadata:\n", b"\nmetadata:\n  ## Usage\n", 1)}, ()),
 "C8 heading between two rules, in a file with no frontmatter": (
     {SKILL: lambda old: b"# Probe\n\nThis skill does not depend on a tool version.\n\n---\n\n## Usage\n\n---\n"},
     ("openspec [C8 meta section] `## Usage`",)),
 # The heading after it proves the text is still judged; the page only this SKILL.md links proves its links
 # are still followed, or C11 would report that page.
 "unreadable SKILL.md, itself and its neighbours still checked": (
     {"skills/api-resilience-testing/SKILL.md": b"\n## Prompt\n\xe7", **NEIGHBOURS},
     (f"api-resilience-testing [unreadable file] skills/api-resilience-testing/SKILL.md: {NOT_UTF8}",
      "api-resilience-testing [C8 meta section] `## Prompt`", *NEIGHBOURS_FOUND)),
 "unreadable reference, neighbours still checked": (
     {"skills/svg-animation/references/regimes/mechanism-linkage.md": b"\n\xe7", **NEIGHBOURS},
     (f"svg-animation [unreadable file] skills/svg-animation/references/regimes/mechanism-linkage.md: {NOT_UTF8}",
      *NEIGHBOURS_FOUND)),
 "directory, dangling link and link to itself named like a page": (
     {GEOMETRY + "probe-dir.md": DIRECTORY, GEOMETRY + "probe-link.md": "does-not-exist",
      GEOMETRY + "probe-loop.md": "probe-loop.md", **NEIGHBOURS},
     (f"r3f-geometry [unreadable file] {GEOMETRY}probe-dir.md: IsADirectoryError: Is a directory",
      f"r3f-geometry [unreadable file] {GEOMETRY}probe-link.md: FileNotFoundError: No such file",
      f"r3f-geometry [unreadable file] {GEOMETRY}probe-loop.md: OSError: ", *NEIGHBOURS_FOUND)),
 # The page itself is readable and has a hit for C9: the checker ended when it printed the name.
 "file name that is not UTF-8": (
     {GEOMETRY + os.fsdecode(b"probe-\xff.md"): PORTUGUESE + b"\nSee `references/nowhere.md`.\n", **NEIGHBOURS},
     (f"r3f-geometry [unreadable file] {GEOMETRY}probe-?.md: the file name is not UTF-8",
      "r3f-geometry/probe-?.md [C1 missing path] inline -> references/nowhere.md",
      "r3f-geometry [C11 orphan reference] references/probe-?.md", *NEIGHBOURS_FOUND)),
 # `rglob` does not enter a linked directory, and the loops of the validator do.
 "unreadable page behind a linked references directory": (
     {"skills/openspec/references": "../../" + PLUGINS + "tdd/references",
      PLUGINS + "tdd/references/track-python-pytest.md": b"\n\xe7", **NEIGHBOURS},
     (f"openspec [unreadable file] skills/openspec/references/track-python-pytest.md: {NOT_UTF8}",
      "openspec [C11 orphan reference] references/track-python-pytest.md", *NEIGHBOURS_FOUND)),
 "unreadable SKILL.md behind a linked skill directory": (
     {"skills/zz-linked": "../" + PLUGINS + "tdd", PLUGINS + "tdd/SKILL.md": b"\n\xe7", **NEIGHBOURS},
     (f"zz-linked [unreadable file] skills/zz-linked/SKILL.md: {NOT_UTF8}", *NEIGHBOURS_FOUND)),
 "reference that links outside the skill, cited and not": (
     {GEOMETRY + "probe-cited.md": "../../../README.md", GEOMETRY + "probe-orphan.md": "../../../CHANGELOG.md",
      "skills/r3f-geometry/SKILL.md": b"\nSee `references/probe-cited.md`.\n", "README.md": lambda old: b"# Probe\n",
      "CHANGELOG.md": lambda old: b"# Probe\n", **NEIGHBOURS},
     ("r3f-geometry [C11 orphan reference] references/probe-orphan.md", *NEIGHBOURS_FOUND)),
}


def plant(target: pathlib.Path, what) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    if what is DIRECTORY:
        target.mkdir()
    elif isinstance(what, str):
        target.symlink_to(what)
    elif callable(what):
        target.write_bytes(what(target.read_bytes()))
    else:
        with target.open("ab") as fh:
            fh.write(what)


def unplant(dst: pathlib.Path, relpath: str) -> None:
    """The copy back to the source's bytes, or without the path when the source has none."""
    target = dst / relpath
    if (SRC / relpath).is_file():
        target.write_bytes((SRC / relpath).read_bytes())
    elif target.is_dir() and not target.is_symlink():
        target.rmdir()
    else:
        target.unlink(missing_ok=True)


def reported(stdout: str) -> list[str]:
    """The findings as `<skill> [<check>] <message>`. One gating C9 hit brings the checker's advisory
    en-unknown lines with it; they are not findings of the case."""
    found, skill = [], ""
    for line in stdout.splitlines():
        if not line.startswith("   ["):
            skill = line
        elif "[en-unknown" not in line:
            found.append(f"{skill} {line.strip()}")
    return found


fails = []
with tempfile.TemporaryDirectory() as td:
    # One copy per run (issue #172). Measured on 2026-09-06 before assuming: a copytree of the catalog
    # costs 0.07 s and a validator run 1.7 s, so the 27 copies were 1.9 s of a 49.1 s run — the wall
    # time is the validator, not the copying. What the single copy buys is less disk churn per PR and
    # one place to prove isolation: each mutation is reverted before the next, and the copy is compared
    # to the source after the loop. Bytes, not text: read_text() normalises line endings, so a text
    # restore would leave the copy different from the source for the case that follows.
    dst = pathlib.Path(td) / "repo"
    shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns(".git", "node_modules"))
    ghost = dst / "claude" / "skills" / "ghost-skill"
    for check, entry in MUTATIONS.items():
        relpath, mutate = entry[0], entry[1]
        expect, fragment = (entry[2] if len(entry) > 2 else (check, ""))
        target = None if relpath is None else dst / relpath
        original = target.read_bytes() if target is not None and target.exists() else None
        try:
            if relpath is None:                       # C7: a wrapper skill with no canonical source
                ghost.mkdir(parents=True)
                (ghost / "SKILL.md").write_text("---\nname: ghost-skill\n---\n")
            else:
                target.write_text(mutate(target.read_text() if original is not None else ""))   # C11 creates its file
            out = subprocess.run([sys.executable, str(dst / "scripts" / "validate-skills.py")], cwd=dst, capture_output=True, text=True).stdout
        finally:                                      # the next case must see the copy clean
            if relpath is None:
                shutil.rmtree(ghost, ignore_errors=True)
            elif original is None:
                target.unlink(missing_ok=True)
            else:
                target.write_bytes(original)
        caught = expect.split()[0] in out and expect in out and fragment in out
        print(f"  {'CAUGHT ' if caught else 'MISSED '} {check}")
        if not caught:
            fails.append(check)
    for label, (planted, expected) in CASES.items():
        try:
            for relpath, what in planted.items():
                plant(dst / relpath, what)
            out = subprocess.run([sys.executable, str(dst / "scripts" / "validate-skills.py")], cwd=dst, capture_output=True, text=True)
        finally:
            for relpath in planted:
                unplant(dst, relpath)
        found = reported(out.stdout)
        ok = (out.returncode == bool(expected) and "skills checked:" in out.stdout and "Traceback" not in out.stderr
              and len(found) == len(expected) and all(any(l.startswith(e) for l in found) for e in expected))
        print(f"  {'OK     ' if ok else 'WRONG  '} {label}")
        if not ok:
            fails.append(label)
            print("".join(f"          {l}\n" for l in (found or ["(no finding)"]) + out.stderr.splitlines()[-1:]), end="")
    # The copy after the loop must be byte-identical to the source: a restore that missed a case would
    # leak its defect into the next one. Compared file by file rather than by re-running the validator —
    # a validator run costs 1.7 s, the comparison milliseconds, and "identical" is the stronger claim.
    ignored = {".git", "node_modules"}
    src_files = {p.relative_to(SRC) for p in SRC.rglob("*") if p.is_file() and not ignored & set(p.relative_to(SRC).parts)}
    dst_files = {p.relative_to(dst) for p in dst.rglob("*") if p.is_file()}
    leaked = sorted(str(r) for r in (src_files ^ dst_files)) + sorted(
        str(r) for r in src_files & dst_files if not filecmp.cmp(SRC / r, dst / r, shallow=False))
    print(f"  {'CLEAN  ' if not leaked else 'LEAKED '} copy byte-identical to the source after all mutations reverted"
          + (f": {', '.join(leaked[:3])}" if leaked else ""))
    if leaked:
        fails.append("copy left dirty after the loop")
missed = sum(f in MUTATIONS for f in fails)
wrong = sum(f in CASES for f in fails)
print(f"\n{len(MUTATIONS)-missed}/{len(MUTATIONS)} defect classes detected, "
      f"{len(CASES)-wrong}/{len(CASES)} exact cases")
sys.exit(1 if fails else 0)
