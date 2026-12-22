#!/usr/bin/env python3
"""Self-test for scripts/validate-agents.py — the gate is itself gated.

A validator nobody tests is a validator that can start passing everything. This builds a throwaway
repository under a temporary directory, plants one defect at a time, and asserts that the check that
owns it fires — and, just as importantly, that a conforming agent produces zero findings.

Each case declares the check id it must provoke, so a defect detected by the WRONG check is a
failure here too: that is how a broad regex quietly starts covering for a rule it was never meant to.

Needs only python3 and PyYAML (which validate-agents.py itself needs). Run from anywhere.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REAL = Path(__file__).resolve().parent / "validate-agents.py"

GOOD = """---
name: {name}
description: >-
  Use this agent when a well formed example is needed. Typical triggers include the self-test of the
  validator and nothing else at all.
model: inherit
color: blue
tools: ["Read", "Grep"]
---

You are an example agent used only by the self-test.

## When to invoke

- **Never in real work.** This file exists so the validator has something valid to accept.
"""


def build(root: Path) -> None:
    (root / "scripts").mkdir(parents=True)
    shutil.copy2(REAL, root / "scripts" / "validate-agents.py")
    (root / "agents").mkdir()
    (root / "plugins").mkdir()
    (root / "agents" / "example-agent.md").write_text(GOOD.format(name="example-agent"),
                                                      encoding="utf-8")


def run(root: Path) -> tuple[int, str]:
    p = subprocess.run([sys.executable, str(root / "scripts" / "validate-agents.py")],
                       capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def accepts(root: Path, label: str) -> bool:
    """An acceptance is proved by SILENCE, not by a zero exit.

    The baseline check at the top of main() has always read the output as well as the code; the
    accepting blocks below read only the code, so a validator that exited zero while reporting
    something would satisfy them — the one case an accepting block exists to rule out (issue #239).
    Same rigour as the baseline, in one place, so the file no longer holds two.

    Prints the check that fired, read as the first bracketed token of a finding line, because
    "was rejected" plus the whole run makes the reader go find it by hand.
    """
    code, out = run(root)
    if code == 0 and "findings: 0" in out:
        print(f"  OK     {label} is accepted")
        return True
    hit = re.search(r"\[([A-Z]\d+)", out)
    which = hit.group(1) if hit else "no check id in the output"
    print(f"  FAIL   {label} was not accepted cleanly — {which}:\n{out}")
    return False


def drop(field: str) -> str:
    """The good agent with one frontmatter line removed."""
    return "\n".join(l for l in GOOD.format(name="example-agent").splitlines()
                     if not l.startswith(f"{field}:")) + "\n"


def replace(old: str, new: str) -> str:
    return GOOD.format(name="example-agent").replace(old, new, 1)


def sized(desc_len: int, body_len: int, name: str = "example-agent") -> str:
    """A conforming agent whose description and stripped body are EXACTLY the lengths asked for.

    The limits are the point: a suite that only ever produces 62, 133 or 163 characters proves that
    a limit fires and never where it sits, so moving the constant breaks nothing. Measured before
    this helper existed: the 33 cases produced body lengths 17, 85 and 163 only, and `BODY_MAX` had
    no witness at all (issue #225, findings 5 and 6).
    """
    # The gate measures `body.strip()`, so the length is built on the STRIPPED form. Measured on the
    # first version of this helper: asking for 19 produced 17 once stripped, which is why the mutant
    # `BODY_MIN = 20 -> 19` still survived a suite that looked like it had a witness there.
    head = "## When to invoke"                       # 17 characters
    if body_len >= 20:
        stripped = head + "\n\n" + "x" * (body_len - 19)
    elif body_len == 19:
        stripped = head + "\nx"
    else:
        stripped = "x" * body_len
    # The padding never ends in whitespace, or `.strip()` would give back a shorter body than asked.
    assert len(stripped) == body_len and stripped == stripped.strip(), (len(stripped), body_len)
    # No blank line between the frontmatter closer and the body: the body's first characters are the
    # heading itself, so an off-by-one in the frontmatter split shows up as a broken heading.
    return (f"---\nname: {name}\n"
            f'description: "{"d" * desc_len}"\n'
            "model: inherit\ncolor: blue\ntools: [\"Read\"]\n---\n" + stripped + "\n")


def plant_text(root: Path, text: str, name: str = "example-agent") -> None:
    (root / "agents" / f"{name}.md").write_text(text, encoding="utf-8")


def plant_heading(root: Path, text: str) -> None:
    """The good agent with its invocation heading replaced by `text`."""
    plant_text(root, replace("## When to invoke", text))


def dated(name: str = "example-agent") -> str:
    """A whole description shaped like a date that does not exist, the input recorded in #418."""
    return sized(200, 200, name=name).replace(f'description: "{"d" * 200}"',
                                              "description: 2024-13-45", 1)


# What A6 answers for each form of the invocation heading (issue #432), planted in place of the heading
# of the good agent. Every answer here is the one commonmark 0.31.2 gives (2026-12-22), except "one
# hash", which renders and is not a section of the level the format asks for. A fence case whose only
# heading is inside the fence cannot tell where the fence ENDS, so each rule about the end has a heading
# on the other side of it.
REFUSED_HEADINGS = (
    ("one hash", "# When to invoke"),
    ("seven hashes", "####### When to invoke"),
    ("four spaces of indentation", "    ## When to invoke"),
    ("a tab of indentation", "\t## When to invoke"),
    ("no space after the hashes", "##When to invoke"),
    ("closing hashes glued to the text", "## When to invoke##"),
    ("text after the closing hashes", "## When to invoke ## now"),
    ("a fence that nothing closes", "```md\n## When to invoke"),
    ("a fence closed by a longer run", "```md\n## When to invoke\n`````"),
    ("a fence closed at another indentation", "```md\n ## When to invoke\n  ```"),
    ("a fence opened with indentation", "   ```md\n## When to invoke\n   ```"),
    ("a fence of tildes", "~~~md\n## When to invoke\n~~~"),
    ("a shorter run does not close the fence", "````md\n```\n## When to invoke\n````"),
    ("another character does not close the fence", "~~~md\n```\n## When to invoke\n~~~"),
    ("a run indented by four spaces does not close the fence", "```md\n    ```\n## When to invoke\n```"),
    ("a run followed by text does not close the fence", "```md\n``` x\n## When to invoke\n```"),
    ("a backtick in the info string of a tilde fence", "~~~ a`b\n## When to invoke\n~~~"),
    ("a fence opened on the line of a list marker", "- ```md\n  ## When to invoke\n  ```"),
    ("a list fence closed at column 0, which opens another",
     "- a\n\n  ```md\n  x\n```\n## When to invoke\n```"),
    ("six spaces after a list marker, an indented block", "-      ## When to invoke"),
    ("four spaces past the text of a list item", "- a\n\n      ## When to invoke"),
    ("four spaces after a line of spaced dashes, which opens no list", "- - -\n    ## When to invoke"),
    ("a list marker indented by four spaces, an indented block", "    - ## When to invoke"),
)
ACCEPTED_HEADINGS = (
    ("six hashes", "###### When to invoke"),
    ("one space of indentation", " ## When to invoke"),
    ("three spaces of indentation", "   ## When to invoke"),
    ("closing hashes", "## When to invoke ##"),
    ("closing hashes of another length, and trailing spaces", "## When to invoke #####  "),
    ("a tab before the closing hash", "## When to invoke\t#"),
    ("after a closed fence", "```md\nx\n```\n\n## When to invoke"),
    ("after a fence closed by a longer run", "```md\nx\n`````\n\n## When to invoke"),
    ("after a fence closed with indentation", "```md\nx\n   ```\n\n## When to invoke"),
    ("after a run indented by four spaces, which opens no fence", "    ```\n\n## When to invoke"),
    ("after a run of two, which opens no fence", "``\n\n## When to invoke"),
    ("after a backtick in the info string, which opens no fence",
     "``` a`b\n\n## When to invoke\n\n```\nx\n```"),
    ("after a tilde fence closed by a longer run", "~~~\nx\n~~~~~\n\n## When to invoke"),
    ("after a run of two tildes, which opens no fence", "~~\n\n## When to invoke"),
    ("after a fence whose closing run has trailing spaces", "```\nx\n```  \n\n## When to invoke"),
    ("several spaces before the closing hashes", "## When to invoke   ##"),
    ("a tab after the text", "## When to invoke\t"),
    ("inside a list item", "10. a\n\n    ## When to invoke"),
    ("on the line of a list marker", "- ## When to invoke"),
    ("after a fence opened on the line of a list marker", "- ```bash\n  x\n  ```\n\n## When to invoke"),
    ("after a fence opened on the line of a number", "1. ```bash\n   x\n   ```\n\n## When to invoke"),
    ("after a list fence closed one column further", "1. a\n\n   ```\n   x\n    ```\n\n## When to invoke"),
    ("after a list fence closed one column before", "1. a\n\n    ```\n    x\n   ```\n\n## When to invoke"),
    ("after a list fence that only the end of the item closes", "- a\n  ```bash\n  x\n\n## When to invoke"),
    ("in a nested item, after a closed fence", "- a\n  - b\n\n    ```\n    x\n    ```\n    ## When to invoke"),
    ("after an item with three spaces past its marker", "-   ```\n    x\n  ## When to invoke"),
    ("under two list markers on one line", "- -\n    ## When to invoke"),
    ("after a line of spaced asterisks and a fence", "* * *\n\n  ```\nx\n  ```\n\n## When to invoke"),
    ("after a fence in a nested item", "- a\n  - b\n\n    ```\n    x\n    ```\n\n## When to invoke"),
)


# (label, expected check id, how to plant it[, fragment the finding must carry])
#
# The fourth element is optional and is asserted IN ADDITION to the check id, never instead of it —
# a defect caught by the right message under the wrong check is still a defect. Use it wherever a
# check owns more than one message: without it, two paths through the same check are
# indistinguishable, which is what let four offset mutants survive the measurement in issue #225.
# Same shape as `scripts/selftest-validate-skills.py`, which reads its own optional element with
# `entry[2] if len(entry) > 2`; one idea, one format (issue #232).
CASES: list[tuple] = [
    ("no frontmatter at all", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text("just a body\n", encoding="utf-8")),
    ("frontmatter that does not parse", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("model: inherit", "model: inherit: broken"), encoding="utf-8")),
    ("missing name", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        drop("name"), encoding="utf-8")),
    ("missing description", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        "---\nname: example-agent\nmodel: inherit\ncolor: blue\ntools: [\"Read\"]\n---\n\n"
        "Body long enough to pass the body check comfortably.\n\n## When to invoke\n\n- **Never.**\n",
        encoding="utf-8")),
    ("missing model", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        drop("model"), encoding="utf-8")),
    ("missing color", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        drop("color"), encoding="utf-8")),
    ("missing tools", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        drop("tools"), encoding="utf-8")),
    ("name does not match the file", "A2", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("name: example-agent", "name: other-agent"), encoding="utf-8")),
    ("name with an illegal character", "A2",
     lambda r: (r / "agents" / "example_agent.md").write_text(
         GOOD.format(name="example_agent"), encoding="utf-8")),
    ("description too short", "A3", lambda r: (r / "agents" / "example-agent.md").write_text(
        "---\nname: example-agent\ndescription: short\nmodel: inherit\ncolor: blue\n"
        "tools: [\"Read\"]\n---\n\nBody long enough to pass the body check comfortably.\n\n"
        "## When to invoke\n\n- **Never.**\n", encoding="utf-8")),
    ("description too long", "A3", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("the self-test of the\n  validator and nothing else at all.",
                "x " * 2600), encoding="utf-8")),
    ("unknown model", "A4", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("model: inherit", "model: gpt-9"), encoding="utf-8")),
    ("unknown color", "A4", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("color: blue", "color: taupe"), encoding="utf-8")),
    ("tools declared empty", "A5", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace('tools: ["Read", "Grep"]', "tools: []"), encoding="utf-8")),
    ("tools not a list", "A5", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace('tools: ["Read", "Grep"]', "tools: Read"), encoding="utf-8")),
    ("tools with a non-string entry", "A5", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace('tools: ["Read", "Grep"]', "tools: [Read, 7]"), encoding="utf-8")),
    ("body too short", "A6", lambda r: (r / "agents" / "example-agent.md").write_text(
        "---\nname: example-agent\ndescription: >-\n  Long enough description for the range check "
        "to accept it here.\nmodel: inherit\ncolor: blue\ntools: [\"Read\"]\n---\n\n"
        "## When to invoke\n", encoding="utf-8")),
    ("no When to invoke section", "A6", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("## When to invoke", "## How to Use"), encoding="utf-8")),
    ("a subdirectory under agents/", "A7",
     lambda r: (r / "agents" / "grouped").mkdir()),
    ("an orphan in a generated tree", "A7", lambda r: (
        (r / "plugins" / "testing" / "agents").mkdir(parents=True),
        (r / "plugins" / "testing" / "agents" / "ghost.md").write_text(
            GOOD.format(name="ghost"), encoding="utf-8"))),

    # ── The eight attacks the bug-hunter-analyst agent found against the first version (issue #205).
    # Two of them were false GREEN, and those two are the reason this block exists: a gate that
    # crashes is loud, a gate that passes a bad agent is not.
    ("name declared with no value", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("name: example-agent", "name:"), encoding="utf-8")),
    ("tools declared as an explicit null", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace('tools: ["Read", "Grep"]', "tools: ~"), encoding="utf-8")),
    ("description declared as null", "A1", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("description: >-\n  Use this agent when a well formed example is needed. Typical "
                "triggers include the self-test of the\n  validator and nothing else at all.",
                "description: null"), encoding="utf-8")),
    ("a directory named like an agent file", "A7",
     lambda r: (r / "agents" / "ghost.md").mkdir()),
    ("bytes that are not UTF-8", "A1",
     lambda r: (r / "agents" / "broken.md").write_bytes(b"---\nname: broken\n\xff\xfe---\n")),
    ("a dangling symlink", "A1",
     lambda r: (r / "agents" / "dangling.md").symlink_to(r / "nowhere" / "missing.md")),
    ("a lone surrogate in name", "A2", lambda r: (r / "agents" / "example-agent.md").write_text(
        replace("name: example-agent", 'name: "\\uD800"'), encoding="utf-8")),
    ("a YAML anchor and alias in the frontmatter", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace('tools: ["Read", "Grep"]', "tools: &t [\"Read\"]\nextra: *t"), encoding="utf-8")),
    ("a generated copy that drifted from its source", "A7", lambda r: (
        (r / "plugins" / "testing" / "agents").mkdir(parents=True),
        (r / "plugins" / "testing" / "agents" / "example-agent.md").write_text(
            replace("color: blue", "color: red"), encoding="utf-8"))),
    # ── issue #225: the twelve findings of the #222 field proof ──────────────────────────────
    ("hashes alone on their line, heading text in the paragraph below", "A6",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("## When to invoke", "##\nWhen to invoke"), encoding="utf-8")),
    ("the only invocation heading lives inside a fenced block", "A6",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("## When to invoke", "## Something else\n\n```md\n## When to invoke\n```"),
         encoding="utf-8")),
    ("model declared as a sequence", "A4",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("model: inherit", "model: [inherit]"), encoding="utf-8")),
    ("color declared as a mapping", "A4",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("color: blue", "color: {a: b}"), encoding="utf-8")),
    ("frontmatter nested deeply enough to exhaust the parser", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace('tools: ["Read", "Grep"]', "tools: " + "[" * 500 + "]" * 500), encoding="utf-8")),
    ("a tools entry that is whitespace only", "A5",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace('tools: ["Read", "Grep"]', 'tools: ["Read", "   "]'), encoding="utf-8")),
    ("a canonical file whose suffix differs only in case", "A1",
     lambda r: (r / "agents" / "rogue.MD").write_text("garbage with no frontmatter\n",
                                                      encoding="utf-8")),
    ("an orphan nested below plugins/<group>/agents/", "A7", lambda r: (
        (r / "plugins" / "testing" / "agents" / "sub").mkdir(parents=True),
        (r / "plugins" / "testing" / "agents" / "sub" / "ghost.md").write_text(
            GOOD.format(name="ghost"), encoding="utf-8"))),
    ("a name whose value ends in a newline", "A2",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("name: example-agent", 'name: "example-agent\n"'), encoding="utf-8")),
    ("a description one character under the minimum", "A3",
     lambda r: (r / "agents" / "example-agent.md").write_text(sized(9, 200), encoding="utf-8")),
    ("a description one character over the maximum", "A3",
     lambda r: (r / "agents" / "example-agent.md").write_text(sized(5001, 200), encoding="utf-8")),
    ("a body one character under the minimum", "A6",
     lambda r: (r / "agents" / "example-agent.md").write_text(sized(200, 19), encoding="utf-8")),
    ("a body one character over the maximum", "A6",
     lambda r: (r / "agents" / "example-agent.md").write_text(sized(200, 10001), encoding="utf-8")),
    # A name that sorts BEFORE the file stem. Every mismatch case in this suite happened to sort
    # after it, so `name != agent` and `name > agent` answered identically and the comparison had no
    # witness — found by reading the survivors of the mutation run, not by reading the code.
    ("a name that differs from the file stem and sorts before it", "A2",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         replace("name: example-agent", "name: aaa"), encoding="utf-8")),
    # ── The two documents that separate the frontmatter split offsets (issue #232) ───────────
    # Both are legitimate malformed inputs, and both are asserted BY MESSAGE. Asserting `[A1` alone
    # cannot tell these paths apart, which is exactly why four offset mutants survived the #225
    # measurement with the suite green.
    #
    # Delimiters present with nothing between them: the closing delimiter needs the newline that ends
    # the FIRST line, at index 3. From there the block is empty ("not a mapping"); from the mutated
    # offset 4 it is missed and the finding becomes "no YAML frontmatter". Until issue #432 the gate
    # searched from 4, and this case pinned the other message.
    ("frontmatter delimiters with nothing between them", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         "---\n---\n\nA body with no frontmatter fields at all, long enough to clear the minimum.\n"
         "\n## When to invoke\n\n- Never. This file exists for the self-test.\n", encoding="utf-8"),
     "not a mapping"),
    # Frontmatter opening with an empty line puts the closing delimiter at index 4 exactly, so it is
    # found from offsets 3 and 4 ("not a mapping") and missed from 5 ("no YAML frontmatter").
    ("frontmatter that opens with an empty line", "A1",
     lambda r: (r / "agents" / "example-agent.md").write_text(
         "---\n\n---\n\n## When to invoke\n\n- Never. This file exists for the self-test, and "
         "carries enough body to clear the minimum.\n", encoding="utf-8"),
     "not a mapping"),
    # ── issue #432: the wrong answers found while measuring #418 ─────────────────────────────
    # The parser raises more than YAMLError while it builds a value, and more than ValueError too: one
    # case per exception type, because a handler that names only the first would crash on the others.
    ("a value shaped like an impossible date", "A1", lambda r: plant_text(r, dated()), "ValueError: month"),
    ("a value tagged as a boolean it is not", "A1",
     lambda r: plant_text(r, replace("color: blue", "color: !!bool x")), "KeyError"),
    ("a value tagged as a timestamp it is not", "A1",
     lambda r: plant_text(r, replace("color: blue", "color: !!timestamp x")), "AttributeError"),
    ("a value tagged as an integer and empty", "A1",
     lambda r: plant_text(r, replace("color: blue", "color: !!int ''")), "IndexError"),
    ("an anchor with no alias, on a scalar", "A1",
     lambda r: plant_text(r, replace("model: inherit", "model: &m inherit")), "`m`"),
    ("an anchor with no alias, on a sequence", "A1",
     lambda r: plant_text(r, replace('tools: ["Read", "Grep"]', 'tools: &t ["Read"]')), "`t`"),
    ("an anchor with no alias, on a key", "A1",
     lambda r: plant_text(r, replace("model: inherit", "&k model: inherit")), "`k`"),
    ("an anchor with no alias, on the whole mapping", "A1",
     lambda r: plant_text(r, replace("---\n", "---\n&r\n")), "`r`"),
    # The parser builds this one, and Python refuses to print it (more than 4300 decimal digits), so the
    # run used to end inside the message about the name.
    ("a name that is an integer too long to print", "A2",
     lambda r: plant_text(r, replace("name: example-agent", "name: 0x" + "F" * 5000)), "is a int"),
    ("an alias to an anchor that does not exist", "A1",
     lambda r: plant_text(r, replace("model: inherit", "model: *gone")), "`gone`"),
    # The real end is on line 2, so the fields below it are body. The next `---` used to be taken as
    # the end, and the agent passed with a frontmatter that is empty.
    ("an empty frontmatter with the fields in the body", "A1",
     lambda r: plant_text(r, "---\n" + GOOD.format(name="example-agent")), "not a mapping"),
    *((f"not the required heading: {label}", "A6", lambda r, text=text: plant_heading(r, text),
       "no `## When to invoke` section") for label, text in REFUSED_HEADINGS),
]


def main() -> int:
    failures = 0
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "repo"

        build(root)
        # The baseline is an acceptance like the others, and now judged by the same helper — its
        # condition is where that helper's rigour came from (issue #239).
        failures += not accepts(root, "a conforming agent produces zero findings")

        for case in CASES:
            label, check, plant = case[0], case[1], case[2]
            fragment = case[3] if len(case) > 3 else ""
            shutil.rmtree(root)
            build(root)
            plant(root)
            code, out = run(root)
            if "Traceback (most recent call last)" in out:
                # A gate that ends by exception reports nothing about the inputs after the bad one.
                # Checked for every case, not only the ones we thought could crash (issue #205).
                print(f"  CRASH  {check}  {label}  — the validator raised instead of reporting:\n{out}")
                failures += 1
            elif code == 0:
                print(f"  MISSED {check}  {label}  — the validator accepted it")
                failures += 1
            elif f"[{check}" not in out:
                print(f"  WRONG  {check}  {label}  — detected, but by another check:\n{out}")
                failures += 1
            elif fragment and fragment not in out:
                # The check fired, but by the other path through it. Print what WAS produced, so the
                # failure is readable without re-running the case by hand.
                print(f"  OTHER  {check}  {label}  — expected the finding to carry "
                      f"{fragment!r}, got:\n{out}")
                failures += 1
            else:
                print(f"  OK     {check}  {label}")

        # A tab after the hashes is a heading every Markdown renderer accepts, so the gate accepts it
        # too (issue #205, attack 8). A gate that rejects what the tool accepts teaches the author to
        # ignore the gate.
        shutil.rmtree(root)
        build(root)
        (root / "agents" / "example-agent.md").write_text(
            replace("## When to invoke", "##\tWhen to invoke"), encoding="utf-8")
        failures += not accepts(root, "A6  a tab after the heading hashes")

        for label, text in ACCEPTED_HEADINGS:
            shutil.rmtree(root)
            build(root)
            plant_heading(root, text)
            failures += not accepts(root, f"A6  {label}")

        # The canonical directory is gone and a generated copy is still published: the state A7 owns,
        # and the one the early return used to hide by never running the check (issue #205, attack 2).
        shutil.rmtree(root)
        build(root)
        (root / "plugins" / "testing" / "agents").mkdir(parents=True)
        shutil.copy2(root / "agents" / "example-agent.md",
                     root / "plugins" / "testing" / "agents" / "example-agent.md")
        shutil.rmtree(root / "agents")
        code, out = run(root)
        if code == 0 or "[A7" not in out:
            print(f"  MISSED A7  a missing canonical directory silenced the orphan check\n{out}")
            failures += 1
        else:
            print("  OK     A7  a missing canonical directory does not silence the orphan check")

        # A conforming generated copy is NOT an orphan: the same file with a source present passes.
        shutil.rmtree(root)
        build(root)
        (root / "plugins" / "testing" / "agents").mkdir(parents=True)
        shutil.copy2(root / "agents" / "example-agent.md",
                     root / "plugins" / "testing" / "agents" / "example-agent.md")
        failures += not accepts(root, "A7  a generated copy with a source is not an orphan")

        # ── issue #225 ── The accepting side of every limit. A rejected case one past the limit
        # proves the check fires; only a case AT the value proves where the limit sits. Without
        # these, moving a constant by one breaks no test — 20 of the 54 mutants that survived the
        # 2026-09-07 measurement sat exactly here.
        for label, text in (
            ("a description of exactly DESCRIPTION_MIN characters", sized(10, 200)),
            ("a description of exactly DESCRIPTION_MAX characters", sized(5000, 200)),
            ("a body of exactly BODY_MIN characters", sized(200, 20)),
            ("a body of exactly BODY_MAX characters", sized(200, 10000)),
        ):
            shutil.rmtree(root)
            build(root)
            (root / "agents" / "example-agent.md").write_text(text, encoding="utf-8")
            failures += not accepts(root, label)

        # A name of exactly 50 characters is legal; the file is renamed so `name != agent` cannot
        # mask the regex. The rejecting side (51) is covered by NAME_RE itself and by the
        # trailing-newline case in CASES.
        shutil.rmtree(root)
        build(root)
        long_name = "a" + "b" * 48 + "c"
        (root / "agents" / "example-agent.md").unlink()
        (root / "agents" / f"{long_name}.md").write_text(sized(200, 200, name=long_name),
                                                         encoding="utf-8")
        failures += not accepts(root, "A2  a name of exactly 50 characters")

        # ── issue #225, finding 12 ── The property every crash guard rests on: the run REACHES the
        # agent after the bad one. Every case above plants exactly one agent, so a gate that died on
        # the first input looked identical to one that judged it. This is what let the A4 crash stay
        # invisible through issue #205's hardening.
        shutil.rmtree(root)
        build(root)
        (root / "agents" / "example-agent.md").write_text(
            replace("model: inherit", "model: [inherit]"), encoding="utf-8")
        (root / "agents" / "zz-broken.md").write_text("no frontmatter at all\n", encoding="utf-8")
        code, out = run(root)
        if "Traceback (most recent call last)" in out:
            print(f"  CRASH  a defective first agent ended the run\n{out}")
            failures += 1
        elif "zz-broken" not in out:
            print(f"  MISSED the agent after the defective one was never checked\n{out}")
            failures += 1
        else:
            print("  OK     a defective agent does not hide the one after it")

        # The same property for the inputs of issue #432, with the bad file in the MIDDLE: the finding
        # belongs to that file, both neighbours are judged, and the good one stays silent.
        middles = (
            ("a value the parser cannot build", dated("bb-bad")),
            ("a name too long to print", sized(200, 200, name="0x" + "F" * 5000)),
        )
        for label, text in middles:
            shutil.rmtree(root)
            build(root)
            plant_text(root, "no frontmatter at all\n", name="aa-broken")
            plant_text(root, text, name="bb-bad")
            plant_text(root, "no frontmatter at all\n", name="zz-broken")
            code, out = run(root)
            reported = re.findall(r"^(\S+)\n   \[A", out, re.M)
            if (code == 1 and "agents checked: 4   findings: 3" in out
                    and reported == ["aa-broken", "bb-bad", "zz-broken"]):
                print(f"  OK     {label} is one finding, and its neighbours are judged")
            else:
                print(f"  MISSED {label}, among several: reported {reported}\n{out}")
                failures += 1

    total = len(CASES) + len(ACCEPTED_HEADINGS) + 4 + 5 + 1 + len(middles)
    print(f"\n{total - failures}/{total} cases passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
