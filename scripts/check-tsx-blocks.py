#!/usr/bin/env python3
"""Type-check every `tsx` block the skills publish, against the versions they declare.

`skills-authoring` requires a block in a type-checked language to compile or to carry an excerpt
marker. Nothing measured it, and on 2026-12-12 118 of 211 complete blocks failed on their own and 48
failed even after their imports were supplied (issue #278).

How it works: each block is written to a throwaway module padded so that a compiler line IS the line
in the Markdown file. A first `tsc` run lists the names the block does not declare. Those names are
completed ONLY from `scripts/tsx-check/completions.json`; a second run type-checks the result.

The table is the whole list of concessions, and it is itself checked — an entry nothing needs any
more is a finding, so it cannot rot into a place where a real defect hides:

- `imports`          names a block may leave out, with the module each one comes from
- `siblings`         per file, names defined in a neighbouring block or left to the reader (`any`)
- `elements`         JSX elements a block registers with `extend()` without the type declaration
- `expected_errors`  per file, errors the skill's own text declares, with an exact count and a reason

What it does NOT cover, on purpose:

- a block marked `// excerpt`: it is a fragment by declaration, and a wrong API inside it goes unseen
- what happens at run time: a block can type-check and still throw when it mounts
- parameters without a type (`noImplicitAny` is off): the examples leave them out for brevity
- what is reached through a sibling name, which is typed `any`
- fences other than `tsx`

Usage: npm ci --ignore-scripts --prefix scripts/tsx-check && scripts/check-tsx-blocks.py [--selftest]
Exit codes: 0 clean, 1 findings, 2 the check could not run (never reported as a pass).
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = ROOT / "scripts" / "tsx-check"
FENCE_OPEN = re.compile(r"^\s*```tsx\b")
FENCE_CLOSE = re.compile(r"^\s*```\s*$")
EXCERPT = re.compile(r"\s*//\s*excerpt\b")
DIAGNOSTIC = re.compile(r"^(block\d+\.tsx)\((\d+),\d+\): error (TS\d+): (.*)$")
UNDECLARED = re.compile(r"Cannot find (?:name|namespace) '([^']+)'|^'([^']+)' refers to a UMD global")
PIN = re.compile(r"`((?:@[\w-]+/)?[\w.-]+)@(\d+(?:\.\d+)*)`")


class CannotRun(Exception):
    """The measurement did not happen. Distinct from a finding, and never a pass."""


def blocks_of(path: pathlib.Path) -> "list[tuple[int, str]]":
    """(line of the opening fence, body) for every tsx block; an unclosed fence runs to the end."""
    lines, found, i = path.read_text(encoding="utf-8").split("\n"), [], 0
    while i < len(lines):
        if FENCE_OPEN.match(lines[i]):
            end = i + 1
            while end < len(lines) and not FENCE_CLOSE.match(lines[end]):
                end += 1
            found.append((i + 1, "\n".join(lines[i + 1:end])))
            i = end
        i += 1
    return found


def compile_dir(work: pathlib.Path) -> "list[tuple[str, int, str, str]]":
    """Run tsc over the directory: (file, line, code, message) for each diagnostic."""
    tsc = KIT / "node_modules" / ".bin" / "tsc"
    run = subprocess.run([str(tsc), "-p", str(work), "--pretty", "false"], cwd=work,
                         capture_output=True, text=True, timeout=300)
    rows = [(m[1], int(m[2]), m[3], m[4]) for m in map(DIAGNOSTIC.match, run.stdout.split("\n")) if m]
    stray = [l for l in run.stdout.split("\n") if re.search(r"\berror TS\d+", l) and not DIAGNOSTIC.match(l)]
    if stray or (run.returncode != 0 and not rows):
        detail = (stray or (run.stdout + run.stderr).strip().split("\n"))[0]
        raise CannotRun(f"tsc exited {run.returncode} with output this script cannot place: {detail[:200]}")
    return rows


def import_line(name: str, module: str) -> str:
    return f"import * as {name} from '{module}'" if name == "THREE" else f"import {{ {name} }} from '{module}'"


def check_pins(skill: pathlib.Path, installed: "dict[str, str]") -> "list[str]":
    """The versions a skill says it was verified against are the ones this run compiles against."""
    page, out = skill / "SKILL.md", []
    for number, line in enumerate(page.read_text(encoding="utf-8").split("\n"), 1) if page.is_file() else ():
        if not line.startswith(">"):
            continue
        for package, version in PIN.findall(line):
            have = installed.get(package)
            if have and have != version and not have.startswith(version + "."):
                out.append(f"{page}:{number}: declares {package}@{version}, this check compiles against {have}")
    return out


def check(skills: pathlib.Path, table: dict, installed: "dict[str, str]") -> "tuple[list[str], Counter]":
    """Every finding for the tree, plus the counts that make the concessions visible."""
    owner = {name: module for module, names in table["imports"].items() for name in names}
    siblings, findings, stats = table["siblings"], [], Counter()
    blocks: "dict[str, tuple[pathlib.Path, str, int]]" = {}
    with_blocks = set()
    for page in sorted(skills.rglob("*.md")):
        for start, body in blocks_of(page):
            with_blocks.add(page.relative_to(skills).parts[0])
            if EXCERPT.match(body):
                stats["excerpts skipped"] += 1
                continue
            blocks[f"block{len(blocks)}.tsx"] = (page, body, start)
    stats["blocks checked"] = len(blocks)
    for skill in sorted(with_blocks):
        findings += check_pins(skills / skill, installed)

    key = {name: page.relative_to(skills).as_posix() for name, (page, _, _) in blocks.items()}
    used_imports, used_siblings, used_elements = set(), set(), set()
    with tempfile.TemporaryDirectory(prefix="tsx-check-") as tmp:
        work = pathlib.Path(tmp).resolve()
        os.symlink(KIT / "node_modules", work / "node_modules")
        (work / "tsconfig.json").write_text((KIT / "tsconfig.json").read_text())
        # Always present: importing fiber is what teaches JSX the three.js elements.
        members = " ".join(f"{name}: any;" for name in table["elements"])
        (work / "elements.d.ts").write_text(
            "import '@react-three/fiber'\n"
            f"declare module '@react-three/fiber' {{ interface ThreeElements {{ {members} }} }}\n")

        def write(prefix: "dict[str, list[str]]") -> None:
            for name, (_, body, start) in blocks.items():
                # `start` newlines put the body's first line on its own Markdown line number.
                (work / name).write_text(";".join(prefix.get(name, [])) + "\n" * start + body + "\nexport {}\n")

        write({})
        prefix: "dict[str, list[str]]" = {}
        wanted = {}
        for name, _, _, message in compile_dir(work) if blocks else ():
            hit = UNDECLARED.search(message)
            if hit:
                wanted.setdefault(name, set()).add(hit[1] or hit[2])
        for name, names in wanted.items():
            for missing in sorted(names):
                if missing in siblings.get(key[name], ()):
                    used_siblings.add((key[name], missing))
                    prefix.setdefault(name, []).append(f"declare const {missing}: any")
                elif missing in owner:
                    used_imports.add(missing)
                    prefix.setdefault(name, []).append(import_line(missing, owner[missing]))
        stats["blocks completed"] = len(prefix)
        write(prefix)
        rows = compile_dir(work) if blocks else []

    for name, (_, body, _) in blocks.items():
        used_elements |= {e for e in table["elements"] if re.search(rf"<{e}\b", body)}

    tolerated = Counter()
    for name, line, code, message in rows:
        page = blocks[name][0]
        rule = next((i for i, e in enumerate(table["expected_errors"])
                     if e["file"] == key[name] and e["code"] == code and e["contains"] in message), None)
        if rule is not None:
            tolerated[rule] += 1
            continue
        findings.append(f"{page}:{line}: {code} {message}")
    for i, entry in enumerate(table["expected_errors"]):
        stats["expected errors"] += tolerated[i]
        if tolerated[i] != entry["count"]:
            findings.append(f"completions.json: expected {entry['count']} {entry['code']} in {entry['file']}, "
                            f"found {tolerated[i]} — fix the example or the entry")

    stats["sibling names"] = len(used_siblings)
    for module, names in table["imports"].items():
        findings += [f"completions.json: no block leaves out `{n}` from {module} any more — remove it"
                     for n in names if n not in used_imports]
    for page, names in siblings.items():
        findings += [f"completions.json: {page} no longer needs the sibling `{n}` — remove it"
                     for n in names if (page, n) not in used_siblings]
    findings += [f"completions.json: no block uses the element <{e}> any more — remove it"
                 for e in table["elements"] if e not in used_elements]
    return findings, stats


def installed_versions() -> "dict[str, str]":
    """Direct dependencies and the versions really on disk; a partial install is not a measurement."""
    if not (KIT / "node_modules" / ".bin" / "tsc").exists():
        raise CannotRun("dependencies are not installed: npm ci --ignore-scripts --prefix scripts/tsx-check")
    out = {}
    for package, pinned in json.loads((KIT / "package.json").read_text())["dependencies"].items():
        manifest = KIT / "node_modules" / package / "package.json"
        if not manifest.is_file():
            raise CannotRun(f"{package} is not installed: npm ci --ignore-scripts --prefix scripts/tsx-check")
        out[package] = json.loads(manifest.read_text())["version"]
        if out[package] != pinned:
            raise CannotRun(f"{package} {out[package]} is installed, package.json pins {pinned}")
    return out


def selftest() -> int:
    """Plant one case at a time in a throwaway tree and compare with what the check must say."""
    installed = installed_versions()
    good = "import { useRef } from 'react'\nimport * as THREE from 'three'\n" \
           "function Box() {\n  const ref = useRef<THREE.Mesh>(null!)\n  return <mesh ref={ref} />\n}"
    bare = {"imports": {}, "siblings": {}, "elements": {}, "expected_errors": []}
    three = installed["three"]
    bad_value = "const size: number = 'wide'"
    expected = {"file": "demo/SKILL.md", "code": "TS2322", "contains": "'string'", "count": 1, "reason": "x"}
    cases = [  # name, block, table overrides, pin, text every finding must contain (None: must be silent)
        ("complete block", good, {}, three, None),
        ("absent export names its line", "import { AbsentThing } from 'three'", {}, three, "SKILL.md:6: TS2305"),
        ("absent property names its line", good + "\nnew THREE.Mesh().spin()", {}, three, "SKILL.md:12: TS2339"),
        ("absent component prop", "import { Html } from '@react-three/drei'\nconst a = <Html glow={1} />", {},
         three, "SKILL.md:7: TS2322"),
        ("excerpt is skipped", "// excerpt\nimport { AbsentThing } from 'three'", {}, three, None),
        ("undeclared name the table does not list", "const a = <Widget />", {}, three, "Cannot find name 'Widget'"),
        ("import the table completes", "const a = useRef(1)", {"imports": {"react": ["useRef"]}}, three, None),
        ("sibling the table completes", "const a = <Widget />", {"siblings": {"demo/SKILL.md": ["Widget"]}},
         three, None),
        ("sibling listed for another file", "const a = <Widget />", {"siblings": {"other/SKILL.md": ["Widget"]}},
         three, "Widget"),
        ("import nothing leaves out", good, {"imports": {"react": ["useMemo"]}}, three, "`useMemo`"),
        ("sibling nothing needs", good, {"siblings": {"demo/SKILL.md": ["Gone"]}}, three, "`Gone`"),
        ("element the table declares", "const a = <waveMaterial />", {"elements": {"waveMaterial": "x"}}, three, None),
        ("element nothing uses", good, {"elements": {"waveMaterial": "x"}}, three, "<waveMaterial>"),
        ("expected error is tolerated", bad_value, {"expected_errors": [expected]}, three, None),
        ("one more than the expected count", bad_value + "\nconst other: number = 'x'",
         {"expected_errors": [expected]}, three, "expected 1 TS2322"),
        ("expected error that is gone", good, {"expected_errors": [expected]}, three, "found 0"),
        ("declared version is not the installed one", good, {}, "0.1", "declares three@0.1"),
        ("declared minor matches any patch", good, {}, three.rsplit(".", 1)[0], None),
    ]
    failed = 0
    for name, block, overrides, pin, want in cases:
        with tempfile.TemporaryDirectory() as tmp:
            page = pathlib.Path(tmp) / "demo" / "SKILL.md"
            page.parent.mkdir()
            page.write_text(f"# Demo\n\n> **Verified against**: `three@{pin}`\n\n```tsx\n{block}\n```\n")
            got, _ = check(pathlib.Path(tmp), {**bare, **overrides}, installed)
        ok = not got if want is None else bool(got) and all(want in g for g in got)
        failed += not ok
        print(f"  {'OK     ' if ok else 'FAILED '} {name}" + ("" if ok else f": {got}"))
    print(f"selftest {'FAILED' if failed else 'OK'}: {len(cases) - failed}/{len(cases)} cases")
    return 1 if failed else 0


def main() -> int:
    args = sys.argv[1:]
    if args not in ([], ["--selftest"]):
        print(f"usage: {sys.argv[0]} [--selftest]", file=sys.stderr)
        return 2
    try:
        if args:
            return selftest()
        table = json.loads((KIT / "completions.json").read_text(encoding="utf-8"))
        findings, stats = check(ROOT / "skills", table, installed_versions())
    except (CannotRun, OSError, subprocess.TimeoutExpired) as exc:
        print(f"::error::tsx blocks were not checked: {exc}", file=sys.stderr)
        return 2
    for finding in findings:
        place = re.match(r"(/.*?):(\d+): (.*)", finding)
        if place:
            path = pathlib.Path(place[1]).relative_to(ROOT)
            print(f"::error file={path},line={place[2]}::{place[3]}")
        else:
            print(f"::error::{finding}")
    print(", ".join(f"{name}: {count}" for name, count in stats.items()) + f", findings: {len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
