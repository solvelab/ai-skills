#!/usr/bin/env python3
"""Whole-repository hygiene gate.

The sibling gates each look at one slice: validate-skills.py walks skills/, scan-secrets.py hunts
credentials, validate-rite.sh reads OpenSpec changes, and CI's wrapper-sync step diffs generated
trees. Nothing looked at the repository as a whole, which is how each of these got in:

  H1 no tracked compiled artifacts   (a .pyc reached release 2.6.0; see #70)
  H2 published skill counts are true (README and marketplace drifted to 27/30 against 32; see #65),
     in README.md, the manifests and every page of docs/en/
  H3 plugin descriptions match the tree (game said "10 topics" over 12 skills, workflow named 5 of
                                         7, and H2 only ever matched `all N`; see #114)

  H4 plugin agent lists match the tree (a published `(N agents: ...)` names exactly the
     agents under plugins/<group>/agents/)

Exit 1 on any finding. Run from the repo root.
Modes: (default) check the tree   |   --selftest inject one defect per check and assert detection.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Mirrors the bytecode rules in .gitignore. Kept in sync by hand on purpose: widening this to every
# conceivable binary would be guesswork about artifacts this repo has never produced.
BYTECODE = re.compile(r"(^|/)__pycache__/|\.py[cod]$")

# Files that publish a skill count, and the shape they publish it in.
COUNT_FILES = ("README.md", ".claude-plugin/marketplace.json", ".claude-plugin/plugin.json")
# The guide pages also publish the total, and a page not listed by name is how two sentences left
# this check when they moved from README.md to docs/en/SETUP.md (#460): every page is read.
DOC_PAGES_DIR = "docs/en"
# Matched against the whole text, not line by line: a hand-wrapped page may break between `all` and
# the number (inside a blockquote too), and it still renders as `all N`; so do a non-breaking space
# and `_all N_`. Not a total: a blank line in between, a shell redirect (`--all 2>/dev/null`), and
# an ordered list item on the next line (`all` / `2. restart`), and a name ending in `_all`.
COUNT_CLAIM = re.compile(
    r"(?<![^\W_])(?<![^\W_]_)(?<![^\W_]__)all"
    r"(?:(?:[^\S\n]|&nbsp;)+|[^\S\n]*\n(?:[^\S\n]|>)*(?!\d[.)][ \t]))"
    r"(?![012]>)(\d+)(?![^\W_])(?!_\d)",
    re.IGNORECASE)
# A parenthetical count that names no members — `(10 topics)`, `(12 skills)`, and the README
# heading shape `(React Three Fiber — 10 topics)`: a number and its noun right before the closing
# parenthesis. It says nothing about which set it counts, so it cannot be checked against the tree;
# the shape itself is the finding. A number compared as `all N`, as in `(all 35 skills)`, is exempt.
UNSCOPED_COUNT_CLAIM = re.compile(r"\b(\d+) (?:topics|skills|agents)\)")

# The shape generate.sh publishes for every plugin group: "<theme> (<N> skill(s): a, b, c)".
MEMBERSHIP_CLAIM = re.compile(r"\((\d+) skills?: ([^)]*)\)")
# The agents ride in a SEPARATE parenthetical, published right after the skills one. They are not
# folded into MEMBERSHIP_CLAIM because its name group is `[^)]*`: anything added inside that
# parenthesis would be read as more skill names and H3 would compare the wrong set.
AGENT_MEMBERSHIP_CLAIM = re.compile(r"\((\d+) agents?: ([^)]*)\)")
MARKETPLACE = ".claude-plugin/marketplace.json"
PLUGIN_SOURCE_PREFIX = "./plugins/"

findings: list[str] = []


def add(check: str, detail: str) -> None:
    findings.append(f"{check}: {detail}")


def tracked_files(root: Path) -> list[str]:
    out = subprocess.run(["git", "-C", str(root), "ls-files"],
                         capture_output=True, text=True, check=True).stdout
    return out.splitlines()


def skill_count(root: Path) -> int:
    return len([p for p in (root / "skills").iterdir() if p.is_dir()])


def check_no_bytecode(root: Path) -> None:
    """H1 — no compiled Python artifact is tracked.

    KNOWN LIMIT: covers the bytecode classes .gitignore names (__pycache__/, *.py[cod]) and nothing
    else — a tracked .so, .class or minified bundle passes. Discovery is `git ls-files`, so an
    ignored-but-present __pycache__ on a developer's machine is correctly not a finding, and a file
    forced in with `git add -f` correctly is. It cannot see a blob already published in a past
    release; removing that needs a history rewrite, which is a separate decision.
    """
    for f in tracked_files(root):
        if BYTECODE.search(f):
            add("H1 tracked bytecode", f"{f} is tracked — untrack it (`git rm --cached`)")


def check_counts(root: Path) -> None:
    """H2 — every published skill count equals the number of directories under skills/, and no
    published file carries a parenthetical count that names no members.

    Two shapes. `all N` is compared with the tree. `(N topics)` / `(N skills)` with no `: names`
    after the noun is refused by shape alone: the text does not say which set it counts, so neither
    the catalog total nor any group is the right number to compare it with. The verifiable forms
    are `all N` (total, this check) and `(N skills: a, b)` (a group, H3).

    KNOWN LIMIT: `all N` is read in the files of COUNT_FILES (README.md, the marketplace and the
    root plugin manifest) and in every *.md under docs/en/; the bare shape is read in those and in
    every plugins/*/.claude-plugin/plugin.json. A count phrased another way — "the 33 skills",
    "33 skills available", "all **33**" — or published in any other file escapes this check and is
    review-only. That blind spot is real and was earned: the sweep that first hunted these counts
    used a pattern requiring the word "skills" after the number and missed `all 30.` in README.md,
    which has no noun after it. For the same reason every `all N` is read as the skill total,
    whatever follows it, and inside fenced code blocks too: a sentence that counts something else,
    or quotes an old total, fails and has to be worded another way. In Markdown the bare shape is
    not read inside fenced code blocks: an illustrative directory tree in README.md once carried
    `(10 topics)` as a comment on `r3f-*`, true at the time and unverifiable by name — a diagram
    comment is not the same class of claim as a heading or a manifest, and it stays review-only.
    """
    real = skill_count(root)
    group_manifests = sorted(str(p.relative_to(root))
                             for p in (root / "plugins").glob("*/.claude-plugin/plugin.json"))
    pages = sorted(str(p.relative_to(root)) for p in (root / DOC_PAGES_DIR).rglob("*.md"))
    if not pages:
        add("H2 missing file", f"{DOC_PAGES_DIR} has no page — update DOC_PAGES_DIR")
    total_files = [*COUNT_FILES, *pages]
    for rel in total_files + group_manifests:
        p = root / rel
        if not p.exists():
            add("H2 missing file", f"{rel} does not exist — update COUNT_FILES")
            continue
        text = p.read_text(encoding="utf-8")
        claimed_at = set()  # offsets of the numbers compared with the tree as `all N`
        for m in COUNT_CLAIM.finditer(text) if rel in total_files else ():
            claimed_at.add(m.start(1))
            claimed = int(m.group(1))
            if claimed != real:
                line_no = text.count("\n", 0, m.start(1)) + 1
                add("H2 stale count",
                    f"{rel}:{line_no} claims {claimed}, `ls skills | wc -l` says {real}")
        in_fence = False
        offset = 0
        for line_no, raw in enumerate(text.splitlines(keepends=True), 1):
            line_start, offset, line = offset, offset + len(raw), raw.rstrip("\n")
            if rel.endswith(".md") and line.lstrip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            for m in UNSCOPED_COUNT_CLAIM.finditer(line):
                if line_start + m.start(1) in claimed_at:
                    continue
                add("H2 unscoped count",
                    f"{rel}:{line_no} publishes `{m.group(0)}` with no member list — nothing in the "
                    "tree can confirm it; write `all N` (catalog total) or `(N skills: <names>)` "
                    "(group membership, checked by H3)")


def plugin_groups(root: Path) -> dict[str, set[str]]:
    base = root / "plugins"
    if not base.is_dir():
        return {}
    return {g.name: {s.name for s in (g / "skills").iterdir() if s.is_dir()}
            for g in sorted(base.iterdir()) if (g / "skills").is_dir()}


def plugin_agents(root: Path) -> dict[str, set[str]]:
    """Agents published per group, by file stem. A group with no agents/ simply has no entry."""
    base = root / "plugins"
    if not base.is_dir():
        return {}
    return {g.name: {a.stem for a in (g / "agents").glob("*.md")}
            for g in sorted(base.iterdir()) if (g / "agents").is_dir()}


def _agent_membership_finding(rel: str, group: str, description: str, expected: set[str]) -> None:
    """H4 — the agents parenthetical, judged the same way H3 judges the skills one.

    Absence is a finding only when the group HAS agents: a group that publishes none has nothing to
    name, and demanding an empty list would put `(0 agents: )` into every other description.
    """
    m = AGENT_MEMBERSHIP_CLAIM.search(description)
    if not m:
        if expected:
            add("H4 plugin agent membership",
                f"{rel} ({group}) ships {len(expected)} agent(s) and publishes no "
                "`(N agents: <names>)` list — regenerate with ./generate.sh")
        return
    if not expected:
        add("H4 plugin agent membership",
            f"{rel} ({group}) publishes an agent list but plugins/{group}/agents/ does not exist — "
            "regenerate with ./generate.sh")
        return
    claimed_count = int(m.group(1))
    names = {n.strip() for n in m.group(2).split(",") if n.strip()}
    extra, missing = sorted(names - expected), sorted(expected - names)
    if extra or missing:
        add("H4 plugin agent membership",
            f"{rel} ({group}) names {len(names)} agent(s) but plugins/{group}/agents/ has "
            f"{len(expected)} — in excess: {extra or 'none'}; missing: {missing or 'none'}; "
            "regenerate with ./generate.sh")
    if claimed_count != len(names):
        add("H4 plugin agent membership",
            f"{rel} ({group}) says {claimed_count} agent(s) but lists {len(names)} names; "
            "regenerate with ./generate.sh")


def _membership_finding(rel: str, group: str, description: str, expected: set[str]) -> None:
    m = MEMBERSHIP_CLAIM.search(description)
    if not m:
        add("H3 plugin description membership",
            f"{rel} ({group}) publishes no `(N skills: <names>)` list — without one the tree "
            "cannot confirm what the plugin ships; regenerate with ./generate.sh")
        return
    claimed_count = int(m.group(1))
    names = {n.strip() for n in m.group(2).split(",") if n.strip()}
    extra, missing = sorted(names - expected), sorted(expected - names)
    if extra or missing:
        add("H3 plugin description membership",
            f"{rel} ({group}) names {len(names)} skills but plugins/{group}/skills/ has "
            f"{len(expected)} — in excess: {extra or 'none'}; missing: {missing or 'none'}; "
            "regenerate with ./generate.sh")
    if claimed_count != len(names):
        add("H3 plugin description membership",
            f"{rel} ({group}) says {claimed_count} skills but lists {len(names)} names; "
            "regenerate with ./generate.sh")


def check_plugin_membership(root: Path) -> None:
    """H3 — every published plugin description names exactly the skills under its tree.

    For each plugins/<g>/skills/ the set of directories is the truth. plugins/<g>/.claude-plugin/
    plugin.json and the marketplace entry whose `source` is ./plugins/<g> must both carry a
    `(N skills: a, b, c)` parenthetical whose names equal that set and whose N equals the number
    of names. A finding names the file, the group, the names in excess and the names missing.

    KNOWN LIMIT: the theme — the text before the parenthetical — is not read at all. A theme that
    says "Kubernetes" over a group of FiveM skills passes; only a human review catches a wrong
    theme. The parenthetical is recognised by one shape (MEMBERSHIP_CLAIM), so a generator that
    changes the format silences this check until the regex follows — the selftest is what makes
    that visible. README.md prose that names skills per plugin (the per-plugin list under Install) is
    not compared with the tree here and is review-only; H2 covers only its counts.
    """
    groups = plugin_groups(root)
    agents = plugin_agents(root)
    for group, expected in groups.items():
        rel = f"plugins/{group}/.claude-plugin/plugin.json"
        p = root / rel
        if not p.is_file():
            add("H3 plugin description membership", f"{rel} is missing — regenerate with ./generate.sh")
            continue
        description = json.loads(p.read_text(encoding="utf-8")).get("description", "")
        _membership_finding(rel, group, description, expected)
        _agent_membership_finding(rel, group, description, agents.get(group, set()))

    mp = root / MARKETPLACE
    if not mp.is_file():
        add("H3 plugin description membership", f"{MARKETPLACE} does not exist")
        return
    seen: set[str] = set()
    for entry in json.loads(mp.read_text(encoding="utf-8")).get("plugins", []):
        source = entry.get("source", "")
        if not source.startswith(PLUGIN_SOURCE_PREFIX):
            continue
        group = source[len(PLUGIN_SOURCE_PREFIX):].strip("/")
        if group not in groups:
            add("H3 plugin description membership",
                f"{MARKETPLACE} entry `{entry.get('name')}` points at {source}, which has no "
                "plugins/<group>/skills/ in the tree")
            continue
        seen.add(group)
        _membership_finding(f"{MARKETPLACE} entry `{entry.get('name')}`", group,
                            entry.get("description", ""), groups[group])
        _agent_membership_finding(f"{MARKETPLACE} entry `{entry.get('name')}`", group,
                                  entry.get("description", ""), agents.get(group, set()))
    for group in sorted(set(groups) - seen):
        add("H3 plugin description membership",
            f"{MARKETPLACE} has no entry with source {PLUGIN_SOURCE_PREFIX}{group} — the group "
            "exists in the tree but is not published")


CHECKS = (check_no_bytecode, check_counts, check_plugin_membership)


# ── selftest ──────────────────────────────────────────────────────────────
# A checker that never fails is not a checker. Injected defects, asserted detected; legitimate
# text, asserted silent.

def _defect_bytecode(tmp: Path) -> None:
    d = tmp / "claude" / "global" / "hooks" / "__pycache__"
    d.mkdir(parents=True, exist_ok=True)
    (d / "injected.cpython-314.pyc").write_bytes(b"\x00")
    subprocess.run(["git", "-C", str(tmp), "add", "-f",
                    "claude/global/hooks/__pycache__/injected.cpython-314.pyc"],
                   check=True, capture_output=True)


def _defect_count(tmp: Path) -> None:
    p = tmp / "README.md"
    text = p.read_text(encoding="utf-8")
    real = skill_count(tmp)
    p.write_text(text.replace(f"all {real}", f"all {real + 7}", 1), encoding="utf-8")


def _defect_unscoped_count(tmp: Path) -> None:
    # The heading shape README.md carried until #114, appended outside any fence: the skill catalog
    # headings moved to docs/en/SKILLS.md (#398), and COUNT_FILES still reads README.md.
    p = tmp / "README.md"
    text = p.read_text(encoding="utf-8")
    p.write_text(text + "\n### Frontend (2 topics)\n", encoding="utf-8")


def _append(path: Path, text: str) -> None:
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def _defect_setup_count(tmp: Path) -> None:
    # The sentence that left the check in #460, on its own line number.
    p = tmp / "docs" / "en" / "SETUP.md"
    real = skill_count(tmp)
    p.write_text(f"wants all {real - 1}.\n" + p.read_text(encoding="utf-8"), encoding="utf-8")


def _defect_page_count(tmp: Path) -> None:
    # A page that publishes no total today, nested, fenced and capitalised: every page is read,
    # not a list of names.
    p = tmp / "docs" / "en" / "sub" / "new.md"
    p.parent.mkdir()
    p.write_text(f"```\nAll {skill_count(tmp) - 1} skills\n```\n", encoding="utf-8")


def _defect_wrapped_count(tmp: Path) -> None:
    _append(tmp / "docs" / "en" / "ARCHITECTURE.md",
            f"\n> The bundle ships all\n> {skill_count(tmp) - 1} skills.\n")


def _defect_spaced_count(tmp: Path) -> None:
    _append(tmp / "docs" / "en" / "OPERATIONS.md", f"\n_all\u00a0{skill_count(tmp) - 1}_\n")


def _defect_page_unscoped(tmp: Path) -> None:
    _append(tmp / "docs" / "en" / "REQUIREMENTS.md", "\nThe frontend group (2 topics).\n")


def _defect_entity_count(tmp: Path) -> None:
    _append(tmp / "docs" / "en" / "SKILLS.md", f"\nall&nbsp;{skill_count(tmp) - 1}\n")


def _defect_group_total(tmp: Path) -> None:
    # A group manifest is not compared as `all N`, so the words must not exempt its number.
    p = tmp / "plugins" / "game" / ".claude-plugin" / "plugin.json"
    text = p.read_text(encoding="utf-8")
    p.write_text(text.replace('"description": "', '"description": "(All 12 skills) ', 1),
                 encoding="utf-8")


def _defect_no_pages(tmp: Path) -> None:
    shutil.rmtree(tmp / "docs" / "en")


def _defect_membership(tmp: Path) -> None:
    # One name swapped in the group manifest: H3 must report both the excess and the missing one.
    p = tmp / "plugins" / "game" / ".claude-plugin" / "plugin.json"
    text = p.read_text(encoding="utf-8")
    assert "r3f-shaders" in text, "plugins/game manifest no longer lists r3f-shaders"
    p.write_text(text.replace("r3f-shaders", "r3f-shadows", 1), encoding="utf-8")


def _clean_text(tmp: Path) -> None:
    # What must stay silent: a correct total in other casings, and text that is not a total.
    real = skill_count(tmp)
    _append(tmp / "docs" / "en" / "SETUP.md",
            f"\n(All {real} skills) and (all\n{real} skills).\n\n"
            "```\nbash install.sh --tool all 2>&1\nnpx skills add x --all 2>/dev/null\nmake all 1>log\n```\n\n"
            "Run them all\n1. clone\n\n1. Install them all\n2. Restart\n\n"
            "Call run_all 3 times.\n\nOr not at all\n\n7 steps follow.\n")


DEFECTS = (("H1 tracked bytecode", _defect_bytecode),
           ("H2 stale count", _defect_count),
           ("H2 stale count: docs/en/SETUP.md:1 ", _defect_setup_count),
           ("H2 stale count: docs/en/sub/new.md", _defect_page_count),
           ("H2 stale count: docs/en/ARCHITECTURE.md", _defect_wrapped_count),
           ("H2 stale count: docs/en/OPERATIONS.md", _defect_spaced_count),
           ("H2 stale count: docs/en/SKILLS.md", _defect_entity_count),
           ("H2 unscoped count: plugins/game", _defect_group_total),
           ("H2 missing file: docs/en", _defect_no_pages),
           ("H2 unscoped count", _defect_unscoped_count),
           ("H2 unscoped count: docs/en/REQUIREMENTS.md", _defect_page_unscoped),
           ("H3 plugin description membership", _defect_membership))


def selftest() -> int:
    global findings
    caught = 0
    cases = DEFECTS + ((None, _clean_text),)  # None: the injected text must raise nothing
    for label, inject in cases:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "repo"
            shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
            subprocess.run(["git", "-C", str(tmp), "init", "-q"], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(tmp), "add", "-A"], check=True, capture_output=True)
            inject(tmp)
            findings = []
            for check in CHECKS:
                check(tmp)
            if label is None:
                if findings:
                    print(f"  FALSE ALARM  {findings}")
                else:
                    print("  SILENT  legitimate text")
                    caught += 1
            elif any(f.startswith(label) for f in findings):
                print(f"  CAUGHT  {label}")
                caught += 1
            else:
                print(f"  MISSED  {label}   <-- the check cannot fire")
    print(f"\n{caught}/{len(cases)} cases passed")
    return 0 if caught == len(cases) else 1


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    for check in CHECKS:
        check(ROOT)
    for f in findings:
        print(f"  {f}")
    print(f"\nrepo hygiene: {len(findings)} findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
