"""Scan the repository for credentials.

Three modes, deliberately different, because they answer different questions:

  (default)     scan the WORKING TREE: every file git tracks, plus untracked files that are not
                ignored. Gates CI: exits 1 on any credential class. This is the part that can be
                kept clean, so this is the part that gates.

  --history     scan every blob in the full git history. Reports only, never gates.
                A secret removed in a later commit is still published, so this is worth
                knowing — but it cannot be fixed by a later commit, and a gate that can
                never go green is a gate everyone learns to ignore.

  --selftest    inject one credential per pattern and assert each class is reported. Gates
                CI beside the scan: a clean tree and a pattern that cannot fire are otherwise
                indistinguishable. Samples are BUILT at run time, never written as literals —
                this file is in the tree the default mode scans, and a literal token here would
                fail the build by design.

No suffix list: every listed file is read unless it is binary (a NUL byte in its first 8000, git's own
test; UTF-16 with a BOM is text). The suffix list this replaced let a token in a `.rs`, a `.html`, a
`.env` or a file without a suffix through in silence (issue #259).

A finding prints file, line and class, NEVER the matched value: the output lands in the CI log.

IPv4 addresses are reported as operational detail, not as a credential class: worth removing from a
public repo, not a breach, and never a reason to fail a build. A four-part version (`1.0.85.0`) has the
same shape as a public address, which is the other reason that class does not gate.

Exit codes: 0 clean, 1 credential in the tree, 2 something could not be read (never a pass).

The placeholder filter applies to the MATCHED TOKEN ONLY. It used to also read the forty
characters before the match, which silenced `test_token = ghp_…` and `<ghp_…>` — a real key
after the word `test` or after `<` passed the gate (issue #117, measured 2026-09-04).

KNOWN LIMIT: the selftest proves each pattern fires on its own sample and stays silent on the
placeholder shapes listed below; it does not read the tree, and it cannot judge a placeholder the
documentation invents that the filter does not know. A token that itself contains a placeholder
word (`ghp_test…`) is silenced on purpose and is not a class this scanner claims; an NKEY seed is the
exception, because its checksum says whether it is real. The pattern set
is what it is: a credential format not listed in PATTERNS passes. A credential inside a binary file is
not seen; the number of binary files skipped is printed. A symlink is not followed: its target is read on
its own if git lists it. A credential glued to the last letter or digit
of an escape is seen only when the escape is a line break or a tab (ESCAPED_BREAK), a doubled backslash
included. After any other, such as `\\012`, `\\f`, `\\v`, `\\b`, `\\0`, `\\u0022`, `\\x1b[0m`, `%0A` or a PowerShell
backtick, only a private key block is reported. An assigned secret whose quotes are escaped (`\\"`), as
inside a JSON string, is not reported.

Usage:  python3 scripts/scan-secrets.py [--history | --selftest]
"""
from __future__ import annotations

import base64
import binascii
import bisect
import collections
import os
import re
import string
import subprocess
import sys
import tempfile
from pathlib import Path

PATTERNS = {
    "AWS access key":     re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub token":       re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b"),
    "GitHub fine-grained token": re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b"),
    "sk- API key":        re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b"),
    "Slack token":        re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    "Google API key":     re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "private key block":  re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "JWT":                re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}"),
    "generic assigned secret": re.compile(
        r"(?i)\b(password|passwd|secret|api[_-]?key|token|access[_-]?key)\b\s*[:=]\s*"
        r"['\"]([^'\"\s]{12,})['\"]"),
    "connection string w/ creds": re.compile(
        r"(?i)\b(postgres|postgresql|mysql|mongodb|redis|amqp)://[^:\s]+:[^@\s]{6,}@"),
    "NKEY seed":          re.compile(r"\bS[AUONCX][A-Z2-7]{56}\b"),
    "public IPv4": re.compile(
        r"\b(?!10\.|127\.|169\.254\.|192\.168\.|172\.(1[6-9]|2\d|3[01])\.|0\.)"
        r"(\d{1,3}\.){3}\d{1,3}\b"),
    "private IPv4": re.compile(
        r"\b(10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3})\b"),
}

# A credential class fails the build. Everything else is reported.
NOT_A_CREDENTIAL = {"private IPv4", "public IPv4"}

# Applied to the matched token only — never to the text around it (see the module docstring).
PLACEHOLDER = re.compile(
    r"(?i)your|example|changeme|xxx|placeholder|<|\.\.\.|dummy|sample|test|fake|redact|REPLACE_ME")

# A line break or a tab written as an escape: two characters, or the hexadecimal forms of the same three. Its last
# character touches the key and hides the word boundary the patterns ask for (issue #457), so the text is also read
# with it as spaces. That second reading only adds: what the plain text shows is reported as before.
ESCAPED_BREAK = re.compile(r"\\(?:[ntr]|x0[9aAdD]|u000[9aAdD])")

SHOWN_PER_CLASS = 20


class CannotScan(Exception):
    """The measurement did not happen. Never reported as a clean tree."""


def git(*args: str, stdin: bytes | None = None) -> bytes:
    run = subprocess.run(["git", *args], input=stdin, capture_output=True)
    if run.returncode != 0:
        raise CannotScan(f"git {args[0]}: {run.stderr.decode(errors='replace').strip()[:200]}")
    return run.stdout


def as_text(data: bytes) -> str | None:
    """The file's text, or None for a binary one."""
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16", errors="replace")
    return None if b"\0" in data[:8000] else data.decode("utf-8", errors="replace")


def is_nkey_seed(value: str) -> bool:
    """True when the checksum an NKEY carries in its last two bytes holds.

    It is what tells a seed from 58 capital letters, and from a made-up one such as `SU` and 56 `A`,
    which opens nothing and is how a test or a page shows the shape."""
    raw = base64.b32decode(value + "======")
    return binascii.crc_hqx(raw[:-2], 0) == int.from_bytes(raw[-2:], "little")


def find(body: str, where: str, hits: dict) -> None:
    """Record (file:line, value) per class. The value is kept to count distinct ones, never to print."""
    # As it is, and with each escaped break as spaces: same length, so a position means the same in both.
    spaced = ESCAPED_BREAK.sub(lambda m: " " * len(m.group(0)), body)
    texts = [body] if spaced == body else [body, spaced]
    line_ends = [m.start() for m in re.finditer("\n", body)]
    for name, rx in PATTERNS.items():
        seen = set()
        for m in (m for text in texts for m in rx.finditer(text)):
            value = m.group(0)
            if m.start() in seen or value != body[m.start():m.end()]:
                continue                                   # seen in the first reading, or runs through a break
            if name == "NKEY seed":                        # the checksum decides, not the word filter:
                if not is_nkey_seed(value):                # `XXX` or `FAKE` turns up in real base32
                    continue
            elif PLACEHOLDER.search(value):
                continue
            if name == "public IPv4" and any(int(o) > 255 for o in value.split(".")):
                continue                                   # a version string, not an address
            seen.add(m.start())
            hits[name].append((f"{where}:{bisect.bisect_left(line_ends, m.start()) + 1}", value))


def scan_worktree(hits: dict) -> tuple[int, int]:
    """(files read, binary files skipped)."""
    root = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n")))
    listed = git("-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard")
    read = binary = 0
    for name in sorted({os.fsdecode(raw) for raw in listed.split(b"\0") if raw}):
        path = root / name
        if path.is_symlink() or not path.is_file():        # deleted in the tree, or a submodule
            continue
        try:
            body = as_text(path.read_bytes())
        except OSError as exc:
            raise CannotScan(f"{name}: {exc.strerror}") from exc
        if body is None:
            binary += 1
            continue
        find(body, name, hits)
        read += 1
    return read, binary


def scan_history(hits: dict) -> tuple[int, int]:
    """Every blob reachable from any ref, once, under the first path git reports for it."""
    paths = {}
    for line in git("rev-list", "--objects", "--all").split(b"\n"):
        sha, _, path = line.partition(b" ")
        if path:
            paths[sha] = os.fsdecode(path)
    kinds = git("cat-file", "--batch-check", stdin=b"\n".join(paths) + b"\n") if paths else b""
    blobs = [line.split()[0] for line in kinds.split(b"\n") if b" blob " in line]
    read = binary = 0
    with subprocess.Popen(["git", "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as reader:
        for sha in blobs:
            reader.stdin.write(sha + b"\n")
            reader.stdin.flush()
            size = int(reader.stdout.readline().split()[2])
            body = as_text(reader.stdout.read(size + 1)[:-1])
            if body is None:
                binary += 1
                continue
            find(body, f"{paths[sha]}@{sha[:10].decode()}", hits)
            read += 1
        reader.stdin.close()
    return read, binary


# ── selftest ──────────────────────────────────────────────────────────────
# One sample per pattern, assembled from pieces so that no line of this file matches a pattern.
# `fill(n)` yields n characters of a fixed alphabet that contains no placeholder word.
_ALPHABET = string.ascii_letters + string.digits


def _fill(n: int) -> str:
    return (_ALPHABET * (n // len(_ALPHABET) + 1))[:n]


def _nkey(letter: str, seed: bool = True, key: bytes = bytes(range(32))) -> str:
    """An NKEY of the type `letter` names, over fixed bytes: the seed, or the public key."""
    kind = (string.ascii_uppercase.index(letter) << 3)
    head = bytes([18 << 3 | kind >> 5, (kind & 31) << 3]) if seed else bytes([kind])
    body = head + key
    return base64.b32encode(body + binascii.crc_hqx(body, 0).to_bytes(2, "little")).decode().rstrip("=")


def _samples() -> dict[str, str]:
    return {
        "AWS access key":            "AKIA" + _fill(16).upper(),
        "GitHub token":              "ghp_" + _fill(36),
        "GitHub fine-grained token": "github_pat_" + _fill(30),
        "sk- API key":               "sk-" + _fill(24),
        "Slack token":               "xoxb-" + _fill(14),
        "Google API key":            "AIza" + _fill(35),
        "private key block":         "-----BEGIN " + "RSA PRIVATE" + " KEY-----",
        "JWT":                       "eyJ" + _fill(12) + "." + _fill(12) + "." + _fill(12),
        "generic assigned secret":   "password = " + '"' + _fill(16) + '"',
        "connection string w/ creds": "postgres://app:" + _fill(10) + "@db.internal/app",
        "NKEY seed":                 _nkey("U"),
        "public IPv4":               ".".join(["203", "0", "113", "7"]),
        "private IPv4":              ".".join(["10", "0", "0", "1"]),
    }


# Written as they appear in a file: a backslash and what follows it, never the control character.
_ESCAPES = [rf"\{e}" for e in (
    "n", "t", "r", "x09", "x0a", "x0A", "x0d", "x0D", "u0009", "u000a", "u000A", "u000d", "u000D")]


def _classes(body: str) -> set[str]:
    hits: dict = collections.defaultdict(list)
    find(body, "<selftest>", hits)
    return set(hits)


def _scan_cases(samples: dict[str, str]) -> tuple[int, int]:
    """Run this script for real, in throwaway repositories: what it reads, prints and returns."""
    token = samples["GitHub token"]
    text = f"first line\nvalue {token}\n".encode()
    cases = [  # label, files, arguments, exit code, text the output must carry
        (f"token in {name}", {name: text}, [], 1, f"{name}:2")
        for name in ("main.rs", "page.html", "LICENSE", ".env", "sub/.env", "Cargo.lock", "node_modules/a.js")
    ] + [
        ("token in a UTF-16 file", {"a.ps1": text.decode().encode("utf-16")}, [], 1, "a.ps1:2"),
        ("token beside bytes that are not UTF-8", {"a.txt": b"\xe9\n" + token.encode() + b"\xe9"}, [], 1, "a.txt:2"),
        ("token in an ignored file", {".gitignore": b"local.env\n", "local.env": text}, [], 0, "no credentials found"),
        ("token in a binary file is counted as skipped", {"a.bin": b"\0" + text}, [], 0, "1 binary"),
        ("four-part version", {"a.md": b"Logitech BRIO 1.0.85.0\n"}, [], 0, "operational detail"),
        ("token only in the history", {"main.rs": text}, ["--history"], 0, "main.rs@"),
        ("directory that is not a repository", None, [], 2, "not scanned"),
        ("file that cannot be read", {"closed.txt": text}, [], 2, "closed.txt"),
    ] + [
        (f"{name} after an escaped line break or tab",
         {"one-line.env": "\n".join(f"A=1{e}{samples[name]}" for e in _ESCAPES).encode()}, [], 1,
         f"[CREDENTIAL] {name}: {len(_ESCAPES)} occurrence(s), 1 distinct\n"
         + "".join(f"      one-line.env:{n}\n" for n in sorted(range(1, len(_ESCAPES) + 1), key=str)))
        for name in PATTERNS if name not in NOT_A_CREDENTIAL
    ]
    passed = total = 0
    for label, files, args, code, expected in cases:
        with tempfile.TemporaryDirectory() as tmp:
            env = {**os.environ, "GIT_CEILING_DIRECTORIES": str(Path(tmp).resolve().parent)}
            run = lambda *cmd: subprocess.run(cmd, cwd=tmp, env=env, capture_output=True, text=True)
            for name, data in (files or {}).items():
                target = Path(tmp, name)
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            if files is not None:
                run("git", "init", "-q")
            if "--history" in args:
                commit = ["git", "-c", "user.name=x", "-c", "user.email=x@localhost", "commit", "-qm"]
                run("git", "add", "."), run(*commit, "add"), run("git", "rm", "-q", *files), run(*commit, "remove")
            if "closed.txt" in (files or {}):
                Path(tmp, "closed.txt").chmod(0)
                if os.access(Path(tmp, "closed.txt"), os.R_OK):
                    print(f"  SKIPPED {label}: this user can read every file")
                    continue
            got = run(sys.executable, str(Path(__file__).resolve()), *args)
        out = got.stdout + got.stderr
        total += 1
        ok = got.returncode == code and expected in out and not any(        # no piece of a value, however cut
            sample[i:i + 8] in out for sample in samples.values() for i in range(len(sample) - 7))
        passed += ok
        print(f"  {'CORRECT' if ok else 'WRONG  '} {label}" + ("" if ok else f"   <-- exit {got.returncode}"))
    return passed, total


def selftest() -> int:
    samples = _samples()
    fired = 0
    for name in PATTERNS:
        if name not in samples:
            print(f"  MISSED  {name}: no sample in the selftest   <-- add one")
            continue
        if name in _classes(samples[name]):
            print(f"  CAUGHT  {name}")
            fired += 1
        else:
            print(f"  MISSED  {name}   <-- the pattern cannot fire")

    # The two shapes the old before-window silenced: a placeholder word BEFORE the token, and the
    # token wrapped in angle brackets. Both are real credentials and must be reported.
    context_cases = [
        ("token after the word test", "test_token = " + samples["GitHub token"], "GitHub token"),
        ("token between angle brackets", "<" + samples["GitHub token"] + ">", "GitHub token"),
        ("key after the word example", "example: " + samples["sk- API key"], "sk- API key"),
    ]
    # One seed per NKEY type: account, user, operator, server, cluster, curve.
    context_cases += [(f"NKEY seed of type {kind}", f"seed={_nkey(kind)}", "NKEY seed") for kind in "AUONCX"]
    # Base32 that happens to spell a placeholder word is still a real seed.
    spelled = _nkey("U", key=base64.b32decode("TEST" * 14)[2:34])
    context_cases.append(("NKEY seed that spells a placeholder word", spelled, "NKEY seed"))
    # Every class after everything that may come before it, and right at the start of the file.
    before = {"nothing": "", "a space": " ", "a quote": "'", "a line break": "\n", **{e: e for e in _ESCAPES},
              "a doubled backslash and n": r"\\n", "two escapes": r"\r\n", "twenty escapes": r"\nA=1" * 20 + r"\n"}
    context_cases += [(f"{name} after {label}", text + samples[name], name)
                      for name in PATTERNS for label, text in before.items()]
    # A connection string runs to its first `@`, through an escaped break and into the next one.
    database = samples["connection string w/ creds"]
    context_cases += [
        ("connection string after a placeholder one and an escaped line break",
         rf"A=redis://example.com:6379/0\nB={database}", "connection string w/ creds"),
        ("connection string after a placeholder one that follows an escaped line break",
         rf"A\nredis://example.com:6379/0,{database}", "connection string w/ creds"),
        ("assigned secret with an escape in its value", "password = " + '"' + _fill(6) + r"\n" + _fill(6) + '"',
         "generic assigned secret"),
    ]
    context_ok = 0
    for label, body, expected in context_cases:
        if expected in _classes(body):
            print(f"  CAUGHT  {label}")
            context_ok += 1
        else:
            print(f"  MISSED  {label}   <-- silenced by the text around the token")

    # Placeholder shapes the scanner must stay silent on, and the class that is reported but
    # never fails the build.
    silent_cases = [
        ("token that is itself a placeholder", "ghp_" + "x" * 36),
        ("connection string with a <password> placeholder", "postgres://app:<password>@db/app"),
        ("NKEY public key", _nkey("U", seed=False)),
        ("NKEY seed whose checksum does not hold", "SU" + "A" * 56),
        ("assigned secret set to a placeholder", "api_key = " + '"' + "REPLACE_ME_WITH_YOURS" + '"'),
    ]
    # The shape of a key inside a longer word, and after the escapes the module docstring leaves out.
    silent_cases += [(f"{name} glued to {text}", text + samples[name])
                     for name in PATTERNS if name not in {"private key block", *NOT_A_CREDENTIAL}
                     for text in ("n", "a_", "0a", "x0a", "u000a", r"\nx", r"\x4a", r"\u004a",
                                  r"\012", r"\a", r"\e", r"\f", r"\N", r"\x0b", r"\x0C", r"\v", r"\b", r"\0", r"\u0022", r"\x1b[0m", "%0A", "`n")]
    # The second reading keeps every filter of the first, and no credential runs through a break.
    silent_cases += [(f"{label} after {e}", e + text) for e in _ESCAPES for label, text in (
        ("placeholder token", "ghp_" + "x" * 36), ("NKEY seed whose checksum does not hold", "SU" + "A" * 56),
        ("four-part version", "1.0.850.0"))]
    silent_cases += [
        ("prompt that ends in an escaped line break", 'x="Password:' + r"\n" + '"+e.getPassword()+"' + r"\n" + '"'),
        ("private key words split by an escaped line break", samples["private key block"].replace("RSA ", r"RSA\n"))]
    # Two addresses without a password and an e-mail are not a connection string, however the lines are joined.
    silent_cases += [(f"addresses and an e-mail joined by {gap}",
                      gap.join(("A=1", "redis://example.com:6379/0", "redis://localhost:6379/1", "MAIL=me@site.io")))
                     for gap in ("\n", *_ESCAPES)]
    quiet = 0
    for label, body in silent_cases:
        got = _classes(body)
        if got:
            print(f"  FALSE POSITIVE  {label}   <-- {sorted(got)}")
        else:
            print(f"  SILENT  {label}")
            quiet += 1

    reported_only = NOT_A_CREDENTIAL == {"private IPv4", "public IPv4"}
    print(f"  {'REPORTED' if reported_only else 'GATED'}  IPv4 addresses are reported, never a credential")
    scans_ok, scans = _scan_cases(samples)

    print(f"\n{fired}/{len(PATTERNS)} patterns fire on their sample, "
          f"{context_ok}/{len(context_cases)} context cases caught, "
          f"{quiet}/{len(silent_cases)} placeholder cases stayed silent, "
          f"{scans_ok}/{scans} end-to-end scans correct")
    return 0 if (fired == len(PATTERNS) and context_ok == len(context_cases)
                 and quiet == len(silent_cases) and reported_only and scans_ok == scans) else 1


# ── main ──────────────────────────────────────────────────────────────────
def main() -> int:
    if "--selftest" in sys.argv:
        return selftest()
    history = "--history" in sys.argv
    hits: dict = collections.defaultdict(list)
    try:
        read, binary = scan_history(hits) if history else scan_worktree(hits)
    except CannotScan as exc:
        print(f"not scanned: {exc}", file=sys.stderr)
        return 2
    scope = "full git history" if history else "working tree"
    print(f"scanned {read} files ({scope}), {binary} binary file(s) skipped\n")

    if not hits:
        print("  no credentials found")
        return 0

    for name, items in sorted(hits.items()):
        tag = "operational detail" if name in NOT_A_CREDENTIAL else "CREDENTIAL"
        places = sorted({where for where, _ in items})
        print(f"  [{tag}] {name}: {len(items)} occurrence(s), {len({v for _, v in items})} distinct")
        for where in places[:SHOWN_PER_CLASS]:
            print(f"      {where}")
        if len(places) > SHOWN_PER_CLASS:
            print(f"      ... and {len(places) - SHOWN_PER_CLASS} more place(s)")

    severe = sorted(k for k in hits if k not in NOT_A_CREDENTIAL)
    if history:
        print(f"\nreport only — history findings cannot be fixed by a later commit"
              f"{'; credential classes present: ' + str(severe) if severe else ''}")
        return 0
    if severe:
        print(f"\nFAIL: credential class(es) in the working tree: {severe}")
        return 1
    print("\nOK: no credential classes in the working tree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
