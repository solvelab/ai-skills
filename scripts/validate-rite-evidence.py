#!/usr/bin/env python3
"""Evidence gate for the skills-rite mandatory groups.

`scripts/validate-rite.sh` makes the mandatory groups structural — present, correctly positioned.
Its own header states what it cannot do: "a ticked box with no probe behind it looks identical to
one with. The gate makes the evidence a required, reviewable artifact; the review is what judges
it." Measured across the archived corpus, that review half did not happen: of 305 ticked boxes in
mandatory groups, 7 carried a command and its output (2%).

This adds the half a script can honestly do.

  R1 evidence shape     a ticked Evidence & Sources box states what was run, not a conclusion
  R2 simulation shape   a ticked Simulation & Field Proof box states what was EXERCISED and observed

and prints, without gating, how dense every mandatory group's evidence is, so a `Quality Gates 0/5`
is visible on the pull request without reading the diff.

Per-kind rules, because the four E boxes do not share a shape — a uniform "command -> output" rule
was measured first and rejected: it failed 14 of 20 historical boxes, including 3 of the 4 in the
most recently written change, all correct as written.

  E.1  paths opened          a repo-relative path AND the commit sha or date it was read at
  E.2  tools probed          at least one `command` -> output pair
  E.3  what could not be probed   names the gap, or states explicitly that there is none
  E.4  scope check           lists a follow-up, or states explicitly that there is none

The simulation group asks a different question — not what was read before writing, but what was RUN
before calling it delivered. Earned on 2026-08-26 (issue #95): a green `--selftest` and a green CI
still shipped two defects that only an end-to-end run through the real harness surfaced.

  S.1  artifact exercised    an `entry point` -> a fragment of the OBSERVED output, or an explicit
                             statement that the change touches no runtime artifact
  S.2  case matrix           counts, not adjectives: n/n fired, n/n silent, n/n escapes
  S.3  what escaped          names it, or states explicitly that nothing did

KNOWN LIMIT — what this gate does NOT do. A passing run is not proof the evidence is real.
  1. It cannot detect fabricated output. A box padded with `-> ok` passes every rule here. This
     repo already designed and rejected a stronger version for that reason
     (`openspec/changes/archive/2026-08-07-add-verify-before-claiming/design.md`): CI can only prove
     a record is well-typed, which converts an obvious defect into a certified one. What is checked
     here is only that a box STATES what the template already requires it to state.
  2. `Quality Gates` and `Validation & Closure` are reported, never gated. Several of their items
     are judgments rather than executions (`Q.3` is "triggers do not collide"), and demanding a
     command there manufactures padding.
  3. Only the four E kinds and the three S kinds have rules. A fifth `E.5` a change invents is
     counted in the density report and otherwise unchecked. Nothing here reads the artifact that S.1
     names: a box can cite a command that was never run, and the gate cannot tell.
  4. Unticked boxes are ignored. The rule is about what a tick claims, not about progress.
  5. Only active changes are read; `openspec/changes/archive/` is history and is never re-litigated.
  6. It fires on nothing in the current corpus — every historical E box passes. That is calibration
     (no false positives on genuine boxes), not proof it works; `--selftest` is what proves that.
  7. E.3, E.4 and S.3 accept any body longer than 120 characters as "names a gap / a follow-up /
     an escape", with no negative word required. The length is a proxy for "says something", chosen
     because a genuine gap statement is rarely short and a regex for "names a gap" would be limit 1
     again. What it lets through: 121 characters of padding that name nothing. Measured on issue
     #117 (2026-09-04) and kept, declared here and exercised by the ESCAPES case of `--selftest`,
     whose expected result is silence.

  8. A gap box is judged by what was written beyond the sentence of the task template, read from
     `openspec/schemas/skills-rite/templates/tasks.md` at run time. A box that does not carry the
     CURRENT sentence, such as one ticked with a superseded wording and nothing else, is judged by
     the looser rule of limit 7 and passes. No similarity threshold separates it from a genuine
     answer: measured on the archive, a superseded E.4 sentence scores 0.69 against the current one,
     and genuine answers built on it score 0.61 to 0.69. It is made visible instead: the density
     report prints a report-only line per such box (never a finding, never the exit code).
  9. The sentence plus one word passes: "<sentence> Checked" is refused only when nothing at all
     follows the sentence. Quality of the answer is not judged, as in limit 7.
  10. If the template cannot be read, or has no E.3/E.4/S.3 box, that is a `template text` finding
     and never a silent skip, so rewording or renumbering the template cannot switch the rule off.

Exit 1 on any finding. Run from the repo root.
Modes: (default) check active changes   |   --selftest inject one defect per rule and assert detection.
"""
from __future__ import annotations

import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path.cwd()
CHANGES = "openspec/changes"

BOX = re.compile(r"^ *- \[(?P<tick>[ x])\] +(?P<id>[A-Z]\.\d+|\d+\.\d+)?(?P<rest>.*)$")
GROUP = re.compile(r"^## +(?P<title>.+?)\s*$")
BACKTICKED = re.compile(r"`([^`]+)`")
ARROW = re.compile(r"->|→")
SHA_OR_DATE = re.compile(r"`[0-9a-f]{7,40}`|\b20\d\d-\d\d-\d\d\b")
PATH_IN_TICKS = re.compile(r"`[^`\s]+\.(?:md|py|sh|ya?ml|json|lua|tsx?|jsx?|cs|sql|toml|ini)[^`]*`")
NEGATIVE = re.compile(r"\bnone\b|\bnothing\b|\bno gaps?\b|\bnenhum", re.I)
# S.2 wants the matrix as numbers. `10/10` and `0 de 6` both count; a sentence claiming "todos os
# casos passaram" does not, which is the whole point of asking for counts.
COUNTS = re.compile(r"\b\d+\s*(?:/|de|of)\s*\d+\b")
# The escape hatch S.1 accepts, paired with NEGATIVE so that "nothing to simulate" reads as a
# deliberate statement rather than an accidental word match.
NO_RUNTIME = re.compile(r"runtime|execut|runnable|artefato|artifact|script|hook|skill", re.I)

# The sentence each gap box carries in the task template. Read at run time, never copied here, so
# rewording the template moves the check with it.
TEMPLATE = "openspec/schemas/skills-rite/templates/tasks.md"
GAP_BOXES = {"E.3": "a gap", "E.4": "a follow-up", "S.3": "an escape"}

findings: list[str] = []

# GitHub turns `::error file=...` into a red annotation on the pull request. During --selftest the
# findings are injected on purpose and their paths do not exist, so annotating them would put four
# bogus failures on a PR whose job passed. Measured on run 31790712710 before this guard existed.
annotate = True


def add(check: str, path: Path, detail: str) -> None:
    # The selftest runs the checks against a temp copy, so the path is not always under ROOT.
    try:
        rel: Path | str = path.relative_to(ROOT)
    except ValueError:
        idx = path.parts.index(CHANGES.split("/")[0]) if CHANGES.split("/")[0] in path.parts else 0
        rel = str(Path(*path.parts[idx:]))
    findings.append(f"{check}: {rel}: {detail}")
    if annotate:
        print(f"::error file={rel}::{check} — {detail}")
    else:
        print(f"    injected: {check} — {detail}")


# ── parsing ───────────────────────────────────────────────────────────────
def parse_boxes(text: str) -> list[tuple[str, str, bool, str]]:
    """Yield (group_title, box_id, ticked, full_text) with continuation lines folded in."""
    out: list[tuple[str, str, bool, str]] = []
    group = ""
    pending: list[str] | None = None
    meta: tuple[str, str, bool] | None = None

    def flush() -> None:
        if pending is not None and meta is not None:
            out.append((meta[0], meta[1], meta[2], " ".join(pending)))

    for line in text.splitlines():
        g = GROUP.match(line)
        if g:
            flush()
            pending, meta = None, None
            group = g.group("title")
            continue
        b = BOX.match(line)
        if b:
            flush()
            box_id = (b.group("id") or "").strip()
            meta = (group, box_id, b.group("tick") == "x")
            pending = [b.group("rest").strip()]
            continue
        if pending is not None and line.strip() and not line.lstrip().startswith("<!--"):
            pending.append(line.strip())
    flush()
    return out


def active_task_files(root: Path) -> list[Path]:
    base = root / CHANGES
    if not base.is_dir():
        return []
    return sorted(
        d / "tasks.md" for d in base.iterdir()
        if d.is_dir() and d.name != "archive" and (d / "tasks.md").is_file()
    )


def template_texts(root: Path) -> tuple[dict[str, str], list[str]]:
    """The template sentence of each gap box, and the reasons it could not be read."""
    path = root / TEMPLATE
    try:
        boxes = parse_boxes(path.read_text(encoding="utf-8"))
    except OSError as e:
        return {}, [f"cannot read the task template {TEMPLATE} ({e.__class__.__name__})"]
    texts = {box_id: body for _g, box_id, _t, body in boxes if box_id in GAP_BOXES}
    problems = [f"the task template has no {i} box with a sentence, so its template text cannot be recognised"
                for i in GAP_BOXES if len(texts.get(i, "")) < 20]
    return {i: s for i, s in texts.items() if len(s) >= 20}, problems


def check_template_text(root: Path) -> None:
    for problem in template_texts(root)[1]:
        add("template text", root / TEMPLATE, problem)


def _gap_ok(box_id: str, body: str, template: dict[str, str]) -> tuple[bool, str]:
    sentence = template.get(box_id)
    if sentence and sentence in body:
        if re.search(r"\w{2,}", body.replace(sentence, "")):
            return True, ""
        return False, (f"repeats the sentence of the template and adds nothing — write "
                       f"{GAP_BOXES[box_id]} beyond it, or state there is none")
    if NEGATIVE.search(body) or len(body) > 120:
        return True, ""
    return False, f"neither names {GAP_BOXES[box_id]} nor states there is none"


# ── R1: evidence shape ────────────────────────────────────────────────────
def _shape_ok(box_id: str, body: str, template: dict[str, str]) -> tuple[bool, str]:
    if box_id == "E.1":
        if not PATH_IN_TICKS.search(body):
            return False, "cites no repo-relative path — name at least one file that was opened"
        if not SHA_OR_DATE.search(body):
            return False, "names no commit sha or date — state when the paths were read"
        return True, ""
    if box_id == "E.2":
        if not (BACKTICKED.search(body) and ARROW.search(body)):
            return False, "states a conclusion, not a probe — record `command` -> a fragment of its output"
        return True, ""
    if box_id in ("E.3", "E.4"):
        return _gap_ok(box_id, body, template)
    return True, ""


def check_evidence_shape(root: Path) -> None:
    template = template_texts(root)[0]
    for tasks in active_task_files(root):
        for group, box_id, ticked, body in parse_boxes(tasks.read_text(encoding="utf-8")):
            if not ticked or "Evidence & Sources" not in group:
                continue
            if box_id not in ("E.1", "E.2", "E.3", "E.4"):
                continue
            ok, why = _shape_ok(box_id, body, template)
            if not ok:
                add("R1 evidence shape", tasks, f"{box_id} {why}")


# ── R2: simulation shape ──────────────────────────────────────────────────
# The evidence group asks what was READ and PROBED before writing. This one asks what was RUN before
# calling it delivered — a different question, so a different shape per box, for the same reason the
# E rules are per kind: a uniform rule rejects boxes that are correct as written.
def _simulation_shape_ok(box_id: str, body: str, template: dict[str, str]) -> "tuple[bool, str]":
    if box_id == "S.1":
        # An explicit "no runtime artifact" is a valid answer: documentation-only work must not be
        # pushed into inventing a simulation, exactly as E.3/E.4 accept an explicit absence.
        if NEGATIVE.search(body) and NO_RUNTIME.search(body):
            return True, ""
        if not (BACKTICKED.search(body) and ARROW.search(body)):
            return False, ("names no entry point and no observed output — record "
                           "`what you ran` -> a fragment of what you SAW, or state explicitly that "
                           "this change touches no runtime artifact")
        return True, ""
    if box_id == "S.2":
        if not COUNTS.search(body):
            return False, ("carries no counts — record the case matrix as numbers (n/n): what had to "
                           "fire and did, what had to stay silent and did, which escapes stayed silent")
        return True, ""
    if box_id == "S.3":
        return _gap_ok(box_id, body, template)
    return True, ""


def check_simulation_shape(root: Path) -> None:
    template = template_texts(root)[0]
    for tasks in active_task_files(root):
        for group, box_id, ticked, body in parse_boxes(tasks.read_text(encoding="utf-8")):
            if not ticked or "Simulation & Field Proof" not in group:
                continue
            if box_id not in ("S.1", "S.2", "S.3"):
                continue
            ok, why = _simulation_shape_ok(box_id, body, template)
            if not ok:
                add("R2 simulation shape", tasks, f"{box_id} {why}")


CHECKS = (check_template_text, check_evidence_shape, check_simulation_shape)


# ── density report (never gates) ──────────────────────────────────────────
def report_density(root: Path) -> None:
    files = active_task_files(root)
    if not files:
        print("  evidence density: no active change to report on")
        return
    print("  evidence density (report only — not a pass/fail result):")
    for tasks in files:
        change = tasks.parent.name
        per: dict[str, list[bool]] = {}
        for group, _box, ticked, body in parse_boxes(tasks.read_text(encoding="utf-8")):
            if not ticked or "(MANDATORY)" not in group:
                continue
            per.setdefault(group.replace(" (MANDATORY)", ""), []).append(bool(ARROW.search(body)))
        if not per:
            continue
        print(f"    {change}")
        for group, marks in per.items():
            print(f"      {group:<22} {sum(marks)}/{len(marks)} boxes carry a command -> output")


def unrecognised_boxes(root: Path) -> list[str]:
    """Ticked gap boxes that pass without carrying the current template sentence (KNOWN LIMIT 8)."""
    template = template_texts(root)[0]
    lines = []
    for tasks in active_task_files(root):
        for _group, box_id, ticked, body in parse_boxes(tasks.read_text(encoding="utf-8")):
            sentence = template.get(box_id)
            if ticked and sentence and sentence not in body and _gap_ok(box_id, body, template)[0]:
                lines.append(f"{tasks.parent.name} {box_id}: does not carry the current template sentence; "
                             "judged by the looser length rule, review it")
    return lines


def report_unrecognised(root: Path) -> None:
    lines = unrecognised_boxes(root)
    if lines:
        print("  gap boxes judged by the looser rule (report only — not a pass/fail result):")
        for line in lines:
            print(f"    {line}")


# ── selftest ──────────────────────────────────────────────────────────────
# A checker that never fails is not a checker. One injected defect per rule, asserted detected.
_SCAFFOLD = """## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Read `scripts/validate-rite.sh` at `429d127` on 2026-08-14
- [x] E.2 `python3 --version` -> `Python 3.14.5`
- [x] E.3 Nothing could not be probed: none outstanding
- [x] E.4 Scope check: none noticed, no follow-ups

## 2. Simulation & Field Proof (MANDATORY)

- [x] S.1 `python3 hook.py < payload.json` -> `findings: 2` on the Portuguese path
- [x] S.2 Matrix: 10/10 defects caught, 6/6 correct cases silent, 4/4 known escapes silent
- [x] S.3 Nothing escaped that was not already documented

## 3. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate x --strict` -> valid
"""


def _seed(tmp: Path) -> Path:
    d = tmp / CHANGES / "selftest-change"
    d.mkdir(parents=True, exist_ok=True)
    p = d / "tasks.md"
    p.write_text(_SCAFFOLD, encoding="utf-8")
    return p


def _break_e1(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] E.1 Read `scripts/validate-rite.sh` at `429d127` on 2026-08-14",
        "- [x] E.1 Read the relevant files"), encoding="utf-8")


def _break_e2(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] E.2 `python3 --version` -> `Python 3.14.5`",
        "- [x] E.2 Probed the tool versions"), encoding="utf-8")


def _break_e3(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] E.3 Nothing could not be probed: none outstanding",
        "- [x] E.3 Checked"), encoding="utf-8")


def _break_e4(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] E.4 Scope check: none noticed, no follow-ups",
        "- [x] E.4 Scope respected"), encoding="utf-8")


def _break_s1(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] S.1 `python3 hook.py < payload.json` -> `findings: 2` on the Portuguese path",
        "- [x] S.1 Simulated the hook and it worked"), encoding="utf-8")


def _break_s2(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] S.2 Matrix: 10/10 defects caught, 6/6 correct cases silent, 4/4 known escapes silent",
        "- [x] S.2 Every case in the matrix passed"), encoding="utf-8")


def _break_s3(tmp: Path) -> None:
    p = _seed(tmp)
    p.write_text(p.read_text(encoding="utf-8").replace(
        "- [x] S.3 Nothing escaped that was not already documented",
        "- [x] S.3 Reviewed"), encoding="utf-8")


# The sentences below are read from the REAL template, so the cases cannot drift from it.
def _set_box(tmp: Path, box_id: str, text: str) -> None:
    p = _seed(tmp)
    p.write_text(re.sub(rf"^- \[x\] {re.escape(box_id)} .*$", lambda _m: f"- [x] {box_id} {text}",
                        p.read_text(encoding="utf-8"), flags=re.M), encoding="utf-8")


def _sentence_only(box_id: str, extra: str = ""):
    def inject(tmp: Path) -> None:
        _set_box(tmp, box_id, (template_texts(tmp)[0][box_id] + " " + extra).strip())
    return inject


def _edit_template(tmp: Path, box_id: str, new_text: str) -> None:
    p = tmp / TEMPLATE
    p.write_text(re.sub(rf"^- \[ \] {re.escape(box_id)} .*?(?=\n- \[|\n##)", lambda _m: new_text,
                        p.read_text(encoding="utf-8"), count=1, flags=re.M | re.S), encoding="utf-8")


def _reworded_template(tmp: Path) -> None:
    _edit_template(tmp, "E.4", "- [ ] E.4 Reworded scope check sentence that was written after this change was opened, "
                   "long enough to pass any length proxy on its own without naming a follow-up")
    _set_box(tmp, "E.4", template_texts(tmp)[0]["E.4"])


def _missing_template(tmp: Path) -> None:
    _seed(tmp)
    (tmp / TEMPLATE).unlink()


def _renumbered_template(tmp: Path) -> None:
    _seed(tmp)
    p = tmp / TEMPLATE
    p.write_text(p.read_text(encoding="utf-8").replace("- [ ] S.3 ", "- [ ] S.9 "), encoding="utf-8")


# (label, finding prefix, token the finding must name, injector)
DEFECTS = (("R1 evidence shape: E.1", "R1 evidence shape", "E.1", _break_e1),
           ("R1 evidence shape: E.2", "R1 evidence shape", "E.2", _break_e2),
           ("R1 evidence shape: E.3", "R1 evidence shape", "E.3", _break_e3),
           ("R1 evidence shape: E.4", "R1 evidence shape", "E.4", _break_e4),
           ("R2 simulation shape: S.1", "R2 simulation shape", "S.1", _break_s1),
           ("R2 simulation shape: S.2", "R2 simulation shape", "S.2", _break_s2),
           ("R2 simulation shape: S.3", "R2 simulation shape", "S.3", _break_s3),
           ("R1 evidence shape: E.3 ticked with only the template sentence", "R1 evidence shape", "E.3",
            _sentence_only("E.3")),
           ("R1 evidence shape: E.4 ticked with only the template sentence", "R1 evidence shape", "E.4",
            _sentence_only("E.4")),
           ("R2 simulation shape: S.3 ticked with only the template sentence", "R2 simulation shape", "S.3",
            _sentence_only("S.3")),
           ("R1 evidence shape: E.4 only the REWORDED template sentence", "R1 evidence shape", "E.4",
            _reworded_template),
           ("template text: template unreadable", "template text", "cannot read", _missing_template),
           ("template text: template without the S.3 box", "template text", "S.3", _renumbered_template))

# Boxes that carry the sentence plus an answer, or an explicit absence: they MUST stay silent.
CONTROLS = (("E.3 sentence plus a gap", _sentence_only("E.3", "Lacuna: a ferramenta X nao foi sondada.")),
            ("E.4 sentence plus none", _sentence_only("E.4", "none")),
            ("S.3 sentence plus nenhum escape", _sentence_only("S.3", "Nenhum escape.")))


# KNOWN LIMIT 7, kept measurable: 125 characters that name no gap and declare none absent. The
# expected result is SILENCE — the case documents what escapes, it does not pretend to catch it.
_PADDING = ("Reviewed the surrounding code paths and the documentation at length before "
            "deciding that this looked fine to me overall today")
# KNOWN LIMIT 8: the E.4 sentence as it stood before #361, ticked with nothing else.
_OLD_E4 = ("Scope check: this change does only what the proposal asked. Adjacent improvements noticed "
           "along the way are listed here as follow-ups, not performed")


def _pad_e3(tmp: Path) -> None:
    _set_box(tmp, "E.3", _PADDING)


def _old_e4(tmp: Path) -> None:
    _set_box(tmp, "E.4", _OLD_E4)


def _sentence_plus_word(tmp: Path) -> None:
    _sentence_only("E.3", "Checked")(tmp)


# (label, injector, whether the report must print a line, None = not checked) — every expected result is no finding
ESCAPES = (("R1 evidence shape: E.3 padded past 120 characters names no gap", _pad_e3, True),
           ("R1 evidence shape: E.4 superseded wording ticked alone (limit 8)", _old_e4, True),
           ("R1 evidence shape: E.3 template sentence plus one word (limit 9)", _sentence_plus_word, None))


def _run_injected(inject) -> tuple[list[str], list[str]]:
    global findings
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "repo"
        shutil.copytree(ROOT, tmp, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
        inject(tmp)
        findings = []
        for run in CHECKS:
            run(tmp)
        return findings, unrecognised_boxes(tmp)


def selftest() -> int:
    global annotate
    annotate = False        # injected paths do not exist; see the note on `annotate`
    assert len(_PADDING) > 120, "the ESCAPES case must exceed the length proxy it documents"
    caught = 0
    for label, check, token, inject in DEFECTS:
        found, _ = _run_injected(inject)
        if any(f.startswith(check) and token in f for f in found):
            print(f"  CAUGHT  {label}")
            caught += 1
        else:
            print(f"  MISSED  {label}   <-- the rule cannot fire")

    clean = 0
    for label, inject in CONTROLS:
        found, _ = _run_injected(inject)
        if found:
            print(f"  FALSE POSITIVE  {label}   <-- a genuine box is refused")
        else:
            print(f"  SILENT  {label}")
            clean += 1

    silent = 0
    for label, inject, reported in ESCAPES:
        found, lines = _run_injected(inject)
        if found:
            print(f"  FIRED   {label}   <-- the known limit no longer holds; update the docstring")
        elif reported is not None and bool(lines) != reported:
            print(f"  REPORT  {label}   <-- expected the report line to be {'printed' if reported else 'absent'}")
        else:
            print(f"  ESCAPED {label}   (no finding, report line {'printed' if reported else 'not required'}, "
                  "as the known limits declare)")
            silent += 1

    print(f"\n{caught}/{len(DEFECTS)} defect classes detected, {clean}/{len(CONTROLS)} genuine boxes silent, "
          f"{silent}/{len(ESCAPES)} known escapes stayed silent")
    return 0 if (caught == len(DEFECTS) and clean == len(CONTROLS) and silent == len(ESCAPES)) else 1


def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    for run in CHECKS:
        run(ROOT)
    print(f"  rite evidence gate: {len(findings)} findings")
    report_density(ROOT)
    report_unrecognised(ROOT)
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
