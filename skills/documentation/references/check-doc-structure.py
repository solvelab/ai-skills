#!/usr/bin/env python3
"""Measure the organization rules of `references/information-architecture.md` against real docs.

The sibling doctrine file states eight page rules. This script implements the ones whose
false-positive rate on a real repository justified a gate; the rules it does NOT implement are named
in the KNOWN LIMIT block below, and the doctrine file records the measurement that put them there.

    check-doc-structure.py FILE [FILE...]        scan the given markdown files
    check-doc-structure.py DIR                   scan every *.md under DIR, recursively
    check-doc-structure.py --rules R1,R2 FILE    run only these rules
    check-doc-structure.py --exclude 'spikes/*' DIR   skip documents nobody navigates
    check-doc-structure.py --list                print the rule table and exit
    check-doc-structure.py --selftest            prove every implemented check still fires

Exit codes: 1 when any finding other than the R6 report is reported, 0 otherwise, 2 on a usage error
or a file or folder that could not be read. A page that is not UTF-8 is judged on what could be decoded,
with a line on stderr. A link that points nowhere is not a page.

KNOWN LIMIT — what this script does NOT judge, and why:

  R5 (reference describes, the why is a link) is not implemented. Deciding whether a sentence is a
     description or a justification is a judgement, and the draft heuristic that looked for causal
     markers reproved correct prose. The doctrine file carries the count.
  R6 (a `###` belongs to the `##` above it) is not implemented as a verdict. Whether a subsection
     belongs to its parent is a question about meaning, not shape. What IS implemented is a size
     signal that points a long parent section at review — it reports, it does not judge, and it
     does not change the exit code.
  A fenced code block is skipped everywhere, and so are indented code, block comments and front
     matter. A rule violated only inside them is not a violation of the document.
  R1 judges a document readers NAVIGATE. A one-shot record — a spike, an ADR, a post-mortem — is
     read start to finish and owes no index; the rule cannot tell the two apart from the text, so
     the consumer draws the line with `--exclude`. A README and its mirrors are exempt by name
     (#417): their contents are a closed list, and R8 bounds their length.
     Measured: without it, 3 of 10 R1 findings on
     `solvelab/ferdinand@66346d4` were spike notes just over the threshold.
  R8 reads where a README section goes from the words of its heading, never from its content. A
     heading `README_SECTION_OWNERS` does not recognize is reported as having no slot in the map,
     which is also what a section the map really has no slot for looks like; the writer tells the two
     apart.
  R4 does not report a missing field. The doctrine says a field that does not apply is omitted,
     never reordered, and the text cannot tell an omitted field from a forgotten one.
  Only GitHub-Flavored Markdown is parsed, and not all of it. Setext headings and HTML tables are
     not read, and HTML blocks other than comments are read as ordinary text: each would take more
     of an HTML or Markdown parser than these rules justify. A Setext or HTML heading takes a number on
     GitHub, so an ATX heading that repeats its text is numbered one short here.
  R1 matches a section by the anchor GitHub generates for it. A link to an `<a name>` written by hand
     above the section works on GitHub and is reported here.
  A page that opens with `---` and a `key:` line is read as opening with front matter, up to the next
     `---`; one that opens with a rule and such a line of prose looks the same.
  An alert nested in a list item or another quote is judged by its type alone. GitHub shows any
     type there as a plain quote, and only an unknown type is reported.
  Three shapes are read more simply than GitHub reads them, to keep the reader small: a pair of `_`
     inside a bare URL is taken as emphasis; a block comment opened in a list item and closed at
     column 0 is taken as ending there; footnotes are not read.
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
import unicodedata
from bisect import bisect_left
from html.entities import html5
from pathlib import Path
from typing import NamedTuple
from urllib.parse import unquote

# ── Constants ─────────────────────────────────────────────────────────────────

#: A document longer than this owes a table of contents (Standard README; Google's `[TOC]` rule).
INDEX_REQUIRED_ABOVE_LINES = 100

#: A table cell longer than this is prose wearing a table's clothes (Google Markdown style guide).
MAX_CELL_CHARS = 120

#: Above this many rows, a table of options becomes an index plus one section per option.
MAX_OPTION_TABLE_ROWS = 25

#: A README, or its mirror, longer than this is over budget (#397). The measured source is R8 in
#: `information-architecture.md`.
README_MAX_LINES = 200

#: A parent section longer than this is reported for review, never failed outright.
LONG_SECTION_LINES = 80

#: Rules whose findings are printed and counted but do not fail the run.
REPORT_ONLY = ("R6",)

#: The five alert types GitHub renders. Anything else renders as a plain blockquote.
GFM_ALERTS = ("NOTE", "TIP", "IMPORTANT", "WARNING", "CAUTION")

#: Heading texts that introduce a table of contents, in the languages this catalog documents in.
INDEX_HEADINGS = ("index", "indice", "sumario", "summary", "contents", "table of contents")

#: The field order every option entry repeats, once per language a facts line may be written in.
#: Portuguese comes first: see `check_anatomy`. Consistency is what makes reference usable.
ANATOMY_FIELD_SETS = (
    ("Tipo", "Padrão", "Faixa", "Recarrega"),  # locale-ok: Portuguese field names the checker reads
    ("Type", "Default", "Range", "Reload"),
)

#: `README.md` and its mirrors, `README.pt-BR.md` and the like. Nested READMEs count: each is its
#: directory's entry document.
README_NAME = re.compile(r"^README(?:\.[A-Za-z]{2,3}(?:-[A-Za-z0-9]+)?)?\.md$")

#: `README.md` and its language mirrors only, the pages R1 exempts: a two-letter language, with an
#: optional region. `README.api.md` or `README.old.md` is another page and owes its index.
README_OR_MIRROR = re.compile(r"^README(?:\.[a-z]{2}(?:-(?:[A-Z]{2}|[0-9]{3}))?)?\.md$")

#: How many of a README's longest sections an R8 finding names.
README_SECTIONS_NAMED = 3

#: Where a README section goes, read from the words of its heading, accent-folded, matched at the
#: start of a word. Drawn from the document map and the ownership table of `SKILL.md`; first match
#: wins. A path under `docs/` is written in the README's own language tree. A heading no row matches
#: is reported as having no slot in the map, never guessed into one.
README_SECTION_OWNERS = (
    (("contribu",), "CONTRIBUTING.md"),
    (("changelog", "release", "history", "historico", "what s new", "novidades"), "CHANGELOG.md"),
    (("roadmap", "todo", "status"), "the issue tracker, not a document"),
    (("install", "instala", "setup", "getting started", "quick start", "quickstart", "inicio rapido",
      "prerequisit", "pre requisit", "configur", "environment", "ambiente", "troubleshoot",
      "problemas"), "docs/<tree>/SETUP.md"),
    (("architect", "arquitet", "how it works", "como funciona", "structure",
      "estrutura", "tech stack", "stack", "design", "components", "componentes"),
     "docs/<tree>/ARCHITECTURE.md"),
    (("api", "endpoint", "rotas"), "docs/<tree>/API.md"),
    (("deploy", "opera", "infra", "runbook", "monitor", "implant", "observab"),
     "docs/<tree>/OPERATIONS.md"),
    (("security", "seguranc", "authentication", "autentica"), "docs/<tree>/SECURITY.md"),
    (("decision", "decis", "adr"), "docs/<tree>/adr/"),
    (("requirement", "requisit", "features", "funcionalidade", "glossar"),
     "docs/<tree>/REQUIREMENTS.md"),
)

OPTION_NAME = re.compile(r"^`([A-Z][A-Z0-9_]*)`$")

# Blocks. A line ends where Markdown ends it, not where `str.splitlines` does.
LINE_END = re.compile(r"\r\n|\r|\n")
YAML_KEY = re.compile(r"""[\w"'][^:]*:(?:\s|$)""")
BLOCK_START = re.compile(
    r"(?P<quote>>)"
    r"|(?P<heading>#{1,6})(?![^ \t])"
    r"|(?P<fence>`{3,}(?=[^`]*$)|~{3,})"
    r"|(?P<comment><!--)"
    r"|(?P<item>[-+*]|(?P<number>[0-9]{1,9})[.)])(?![^ \t])"
)
SETEXT_UNDERLINE = re.compile(r"(?:=+|-+)[ \t]*$")
UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
DELIMITER_CELL = re.compile(r":?-+:?")
ALERT = re.compile(r"\[!([^\s\[\]][^\[\]]*)\](?![(\[:])")

# Inline text. No expression here may scan far and fail at every start: a 1 MB line of one repeated
# character has to stay readable.
INLINE = re.compile(
    r"\\[!-/:-@\[-`{-~]|`+|&(?:#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});"
    r"|<|!?\[|\]|\*+|_+|~+"
)
AUTOLINK = re.compile(r"<([A-Za-z][A-Za-z0-9+.-]{1,31}:[^\s<>]*|[\w.+-]+@[\w.-]+)>")
HTML_TAG = re.compile(
    r"""</?[A-Za-z][A-Za-z0-9-]*(?:\s+[A-Za-z_:][\w.:-]*(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s"'=<>`]+))?)*"""
    r"\s*/?>"
)
A_HREF = re.compile(r"""<a\s(?:.*?\s)?href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I | re.S)
SPACES = re.compile(r"\s*")
LINK_ADDRESS = re.compile(
    r"<((?:[^<>\n\\]|\\.)*)>"
    r"|((?!<)(?:[^\s()\\]|\\[()]|\\(?![()])"
    r"|\((?:[^\s()\\]|\\[()]|\\(?![()])|\([^\s()]*\))*\))*)"
)
LINK_TITLE = re.compile(r""""(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*'|\((?:[^()\\]|\\.)*\)""", re.S)
LINK_LABEL = re.compile(r"\[((?:[^\[\]\\]|\\.){0,999})\]", re.S)
LINK_DEFINITION = re.compile(r"\[(?!\^)((?:[^\[\]\\]|\\.){1,999})\]:", re.S)
REST_OF_LINE_BLANK = re.compile(r"[ \t]*(?:\n|$)")
ENTITY = re.compile(r"&(?:#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6}|[A-Za-z][A-Za-z0-9]{1,31});")
ESCAPED = re.compile(r"\\([!-/:-@\[-`{-~])")

#: What GitHub keeps in an anchor: these categories, and the symbols Unicode counts as letters
#: (`Ⓐ`), beside the space, the hyphen and the two joiners.
ANCHOR_CATEGORIES = ("Lu", "Ll", "Lt", "Lm", "Lo", "Mn", "Mc", "Me", "Nd", "Nl", "Pc")
CIRCLED_LETTERS = re.compile(
    "[\u24b6-\u24e9\U0001f130-\U0001f149\U0001f150-\U0001f169\U0001f170-\U0001f189]"
)

RULES = {
    "R1": "a document over %d lines, README aside, carries an index covering every '##'"
    % INDEX_REQUIRED_ABOVE_LINES,
    "R2": "no table cell over %d characters" % MAX_CELL_CHARS,
    "R3": "a table of options stops at %d rows" % MAX_OPTION_TABLE_ROWS,
    "R4": "an option entry repeats the same fields in the same order",
    "R6": "a parent section over %d lines is reported for review" % LONG_SECTION_LINES,
    "R7": "an alert uses one of the five types GitHub renders",
    "R8": "a README, and its mirror, stays within %d lines" % README_MAX_LINES,
}


# ── Findings ──────────────────────────────────────────────────────────────────


class Finding:
    """One reported defect. `line` is 1-indexed; 0 means the document as a whole."""

    def __init__(self, path: str, line: int, rule: str, message: str) -> None:
        self.path = path
        self.line = line
        self.rule = rule
        self.message = message

    def render(self) -> str:
        where = "%s:%d" % (self.path, self.line) if self.line else self.path
        return "%s: [%s] %s" % (where, self.rule, self.message)


# ── Parsing ───────────────────────────────────────────────────────────────────


class Heading(NamedTuple):
    """An ATX heading. `nested` is one inside a quote or a list item: it has an anchor, no section."""

    line: int
    level: int
    text: str
    shown: str
    anchor: str
    nested: bool


class Page(NamedTuple):
    """One document as GitHub reads it. Every line number is the file's own, 1-indexed."""

    #: The file's lines, with what is not text (code blocks, comments, front matter) blanked, so
    #: the count and the reported numbers stay true.
    lines: list[str]
    headings: list[Heading]
    #: (header's line number, [(line number, cells), ...]); the first row is always the header.
    #: Each row carries its OWN line number: the delimiter row is not in the list and still takes
    #: a line, so an offset from the start drifts by one — measured on `docs/REFERENCE.md` of
    #: `solvelab/ferdinand@66346d4`, where a cell at line 219 was reported at 220.
    tables: list[tuple[int, list[tuple[int, list[str]]]]]
    #: (line number, type) of every alert marker.
    alerts: list[tuple[int, str]]
    #: (first line number, source) of every heading, paragraph and table cell, in page order.
    texts: list[tuple[int, str]]
    #: Address of every link definition, by normalized label.
    refs: dict[str, str]
    #: (line number of the opening fence, lines inside) of every fenced block, for the layout checker
    #: (#441). The lines are the file's own, quote marks and indentation included.
    fences: list[tuple[int, list[str]]]


def front_matter(lines: list[str]) -> int:
    """How many lines the YAML front matter takes; 0 when the page only opens with a rule."""
    if not lines or lines[0].rstrip(" \t") != "---":
        return 0
    first = next((l for l in lines[1:] if l.strip() and not l.startswith("#")), "")
    if not YAML_KEY.match(first):
        return 0
    return next((n for n, l in enumerate(lines[1:], 2) if l.rstrip(" \t") in ("---", "...")), 0)


def skip_space(line: str, pos: int, col: int) -> tuple[int, int]:
    """Position and column of the next character that is not blank; a tab stops every 4 columns."""
    while pos < len(line) and line[pos] in " \t":
        col += 4 - col % 4 if line[pos] == "\t" else 1
        pos += 1
    return pos, col


def pass_quote_mark(line: str, pos: int, col: int) -> tuple[int, int, int]:
    """`skip_space` from after the `>` at `pos`, and the column the quote's content starts at."""
    base = col + 1
    pos, col = skip_space(line, pos + 1, base)
    return pos, col, base + (col > base)  # one space belongs to the mark


def cells_of(row: str) -> list[str]:
    """The cells of a table line. `\\|` is text inside the cell, code spans included (#257)."""
    cells = [c.strip(" \t").replace("\\|", "|") for c in UNESCAPED_PIPE.split(row.strip(" \t"))]
    # An outer pipe leaves an empty piece at its end of the line, and outer pipes are optional.
    if not cells[0]:
        del cells[0]
    if cells and not cells[-1]:
        del cells[-1]
    return cells


def read_blocks(source: str) -> Page:
    """Walk the page once, as GitHub's parser does: quotes and list items that hold one open leaf.

    What a line is depends on where it sits: `## x` is a heading, a line of code or the rest of a
    paragraph. Not a full parser: Setext headings, and HTML blocks other than comments, are read as
    paragraphs.
    """
    lines = LINE_END.split(source)
    if not lines[-1]:
        lines.pop()
    found: list[tuple[int, int, str, bool]] = []
    tables: list[tuple[int, list[tuple[int, list[str]]]]] = []
    alerts: list[tuple[int, str]] = []
    texts: list[tuple[int, str | list[str]]] = []  # a cell or heading, or the lines of a paragraph
    # Open containers, outermost first: 0 for a quote, the content's indent for a list item.
    stack: list[int] = []
    quotes: list[int] = []  # where the quotes are in `stack`, so a blank line costs no walk
    fences: list[tuple[int, list[str]]] = []
    leaf = ""  # what the last line left open: "text", "table", "fence", "comment" or nothing
    fence = ""
    fresh = False  # the innermost container is a quote with nothing in it yet
    hollow = False  # the last line opened a list item and wrote nothing in it

    head = front_matter(lines)
    lines[:head] = [""] * head
    for i in range(head, len(lines)):
        line = lines[i]
        if leaf == "comment":
            # Not closed by its container: the browser hides everything up to the `-->`.
            lines[i] = ""
            leaf = "" if "-->" in line else leaf
            continue

        # Which open containers does the line continue? `base` is the column their content starts at.
        pos, col = skip_space(line, 0, 0)
        depth = base = 0
        while depth < len(stack):
            if pos == len(line):  # a blank line stays in list items and leaves the first quote
                at = bisect_left(quotes, depth)
                depth = quotes[at] if at < len(quotes) else len(stack)
                break
            if stack[depth] and col - base >= stack[depth]:
                base += stack[depth]
            elif not stack[depth] and col - base < 4 and line[pos] == ">":
                pos, col, base = pass_quote_mark(line, pos, col)
            else:
                break
            depth += 1
        if leaf == "fence" and depth == len(stack):
            lines[i] = ""
            mark = line[pos:].rstrip(" \t")
            if col - base < 4 and len(mark) >= len(fence) and not mark.strip(fence[0]):
                leaf = ""
            else:
                fences[-1][1].append(line)
            continue
        if hollow and pos == len(line) and depth == len(stack):
            depth -= 1  # an item may start with one blank line, not with two
        hollow = False

        # A thematic break is the rest of the line made of one mark. Where that rest starts is found
        # once, because `- - - x` asks at every item.
        mark = line.rstrip(" \t")[-1:]
        rule_from = len(line.rstrip(" \t" + mark)) if mark in ("-", "*", "_") else len(line)
        while True:
            goes_on = leaf == "text" and depth == len(stack)
            start = BLOCK_START.match(line, pos) if col - base < 4 else None
            kind = (start.lastgroup or "") if start else ""
            if pos == len(line):
                kind = "blank"
            elif col - base >= 4:
                kind = "" if leaf == "text" else "code"
            elif goes_on and SETEXT_UNDERLINE.match(line, pos):
                kind = "rule"  # a Setext heading is not read, but it ends the paragraph
            elif pos >= rule_from and line.count(mark, pos) >= 3:
                kind = "rule"
            elif kind == "item" and goes_on and (
                int(start["number"] or 1) != 1 or not line[start.end():].strip(" \t")
            ):
                kind = ""  # neither an empty item nor a list that starts at 2 ends a paragraph

            if not kind and leaf == "text":
                # Also a line that left its quote or item: a paragraph goes on without the marks.
                table = goes_on and col - base < 4 and line[pos] in "|:-"
                cells = cells_of(line[pos:]) if table else []
                if cells and all(DELIMITER_CELL.fullmatch(c) for c in cells):
                    header = cells_of(texts[-1][1][-1])
                    if len(header) == len(cells):
                        texts[-1][1].pop()
                        tables.append((i, [(i, header)]))
                        texts.extend((i, c) for c in header)
                        leaf = "table"
                        break
                texts[-1][1].append(line[pos:])
                break
            if not kind and leaf == "table" and depth == len(stack):
                # GitHub drops the cells past the header's.
                cells = cells_of(line[pos:])[: len(tables[-1][1][0][1])]
                if cells:
                    tables[-1][1].append((i + 1, cells))
                    texts.extend((i + 1, c) for c in cells)
                    break

            if depth < len(stack):
                del stack[depth:]
                del quotes[bisect_left(quotes, depth):]
                fresh = False
            leaf = ""
            if kind == "blank":
                break
            opens_quote, fresh = fresh, kind == "quote"
            if kind == "quote":
                quotes.append(depth)
                stack.append(0)
                pos, col, base = pass_quote_mark(line, pos, col)
            elif kind == "item":
                after = col + start.end() - pos
                pos, col = skip_space(line, start.end(), after)
                hollow = pos == len(line)
                # Five spaces or more after the marker are one space and indented code.
                content = after + 1 if hollow or col - after > 4 else col
                stack.append(content - base)
                base = content
            elif kind == "heading":
                text = line[start.end():].strip(" \t")
                bare = text.rstrip("#")
                if not bare or bare[-1] in " \t":
                    text = bare.rstrip(" \t")
                found.append((i + 1, len(start[0]), text, bool(stack)))
                texts.append((i + 1, text))  # an index may be written as headings in a list
                break
            elif kind == "":
                texts.append((i + 1, [line[pos:]]))
                leaf = "text"
                alert = ALERT.match(line, pos) if opens_quote else None
                if alert:
                    alerts.append((i + 1, alert[1]))
                break
            else:
                if kind == "fence":
                    leaf, fence = kind, start[0]
                    fences.append((i + 1, []))
                elif kind == "comment" and "-->" not in line[pos:]:
                    leaf = kind
                if kind != "rule":
                    lines[i] = ""
                break
            depth = len(stack)

    refs: dict[str, str] = {}
    blocks = [
        (n, t if isinstance(t, str) else take_definitions("\n".join(t), refs)) for n, t in texts
    ]
    return Page(lines, number_headings(found, refs), tables, alerts, blocks, refs, fences)


def label_key(label: str) -> str:
    return " ".join(label.split()).casefold()


def take_definitions(text: str, refs: dict[str, str]) -> str:
    """The paragraph without the link definitions it opens with, which go to `refs`."""
    at = 0
    while True:
        label = LINK_DEFINITION.match(text, at)
        address, end = read_target(text, label.end()) if label else ("", 0)
        rest = REST_OF_LINE_BLANK.match(text, end)
        if address and not rest:  # what looked like a title is the next line of text
            address, end = read_target(text, label.end(), titled=False)
            rest = REST_OF_LINE_BLANK.match(text, end)
        if not address or not rest:
            return text[at:]
        refs.setdefault(label_key(label[1]), address)
        at = rest.end()


def number_headings(found: list[tuple[int, int, str, bool]], refs: dict[str, str]) -> list[Heading]:
    """Every heading with its anchor. A repeated one gets `-1`, `-2`, counted over the whole page."""
    out = []
    seen: dict[str, int] = {}
    for line, level, text, nested in found:
        shown = rendered_text(text, refs)
        base = anchor = anchor_of(shown)
        while anchor in seen:
            seen[base] += 1
            anchor = "%s-%d" % (base, seen[base])
        seen[anchor] = 0
        out.append(Heading(line, level, text, shown, anchor, nested))
    return out


def headings(page: Page) -> list[Heading]:
    """The headings that open a section."""
    return [h for h in page.headings if not h.nested]


def decode_entities(text: str) -> str:
    """`&amp;` is `&`. An unknown name stays: `html.unescape` alone reads `&copyright;` as `©right;`."""
    return ENTITY.sub(
        lambda m: html.unescape(m[0]) if m[0][1] == "#" or m[0][1:] in html5 else m[0], text
    )


def read_target(source: str, at: int, titled: bool = True) -> tuple[str, int]:
    """Address of a link written from `at`, and where it and its optional title end."""
    m = LINK_ADDRESS.match(source, SPACES.match(source, at).end())
    if not m:
        return "", at
    end = m.end()
    gap = SPACES.match(source, end).end()
    title = LINK_TITLE.match(source, gap) if titled and gap > end else None
    return decode_entities(ESCAPED.sub(r"\1", m[1] or m[2] or "")), title.end() if title else end


def is_punctuation(char: str) -> bool:
    return char in "$+<=>^`|~" or unicodedata.category(char)[0] == "P"


def drop_emphasis(marks: list[list], out: list[str]) -> None:
    """Remove from `out` the `*`, `_` and `~` that pair up; one that pairs with nothing is text.

    CommonMark's delimiter algorithm. `floor` remembers where a search already failed, which keeps
    a long line of unpaired marks from being searched again for each one of them.
    """
    openers: list[list] = []
    floor: dict[tuple[str, bool, int], int] = {}
    for closer in marks:
        slot, char, size, opens, closes = closer
        key = (char, opens, size if char == "~" else size % 3)
        while closes and closer[2]:
            at = len(openers) - 1
            while at >= 0 and openers[at][0] >= floor.get(key, 0):
                other = openers[at]
                if other[1] == char and (
                    other[5] == size
                    if char == "~"
                    else not ((other[4] or opens) and (other[5] + size) % 3 == 0 and size % 3)
                ):
                    break
                at -= 1
            else:
                floor[key] = slot
                break
            used = size if char == "~" else 2 if min(openers[at][2], closer[2]) >= 2 else 1
            openers[at][2] -= used
            closer[2] -= used
            out[openers[at][0]] = char * openers[at][2]
            del openers[at + bool(openers[at][2]):]
        out[slot] = char * closer[2]
        if opens and closer[2]:
            openers.append(closer + [size])


def read_inline(source: str, refs: dict[str, str]) -> tuple[str, list[str]]:
    """What a reader sees of inline Markdown, and the address of every link in it."""
    out: list[str] = []
    addresses: list[str] = []
    marks: list[list] = []  # [index in out, character, how many left, can open, can close]
    brackets: list[tuple[int, int, bool, int]] = []  # (index in out, position, image, len(marks))
    newest = -1  # position of the last bracket opened
    linked = -1  # a link holds no link: a `[` before this position can only be text
    ticks: dict[int, list[int]] = {}
    for m in re.finditer("`+", source):
        ticks.setdefault(len(m[0]), []).append(m.start())
    last_comment_end = source.rfind("-->")

    at = 0
    while True:
        m = INLINE.search(source, at)
        if not m:
            out.append(source[at:])
            break
        out.append(source[at:m.start()])
        token, start, at = m[0], m.start(), m.end()
        if token[0] == "\\":
            out.append(token[1])
        elif token[0] == "&":
            out.append(decode_entities(token))
        elif token[0] == "`":
            closing = ticks.get(len(token), [])
            n = bisect_left(closing, at)
            if n == len(closing):
                out.append(token)
                continue
            code = source[at:closing[n]].replace("\n", " ")
            at = closing[n] + len(token)
            out.append(code[1:-1] if code[0] == code[-1] == " " and code.strip(" ") else code)
        elif token == "<":
            if source.startswith("<!--", start) and last_comment_end >= start + 2:
                at = source.index("-->", start + 2) + 3
                continue
            auto = AUTOLINK.match(source, start)
            tag = auto or HTML_TAG.match(source, start)
            at = tag.end() if tag else at
            out.append(auto[1] if auto else "" if tag else token)
            href = A_HREF.match(tag[0]) if tag and not auto else None
            if href:
                addresses.append(decode_entities(href[1] or href[2] or href[3] or ""))
        elif token in ("[", "!["):
            brackets.append((len(out), start, token == "![", len(marks)))
            newest = start
            out.append(token)
        elif token == "]":
            address = None
            slot, opened, image, inner = brackets.pop() if brackets else (0, -1, False, 0)
            if opened >= 0 and (image or opened > linked):
                if source.startswith("(", at):
                    address, end = read_target(source, at + 1)
                    end = SPACES.match(source, end).end() + 1
                    address = address if source.startswith(")", end - 1) else None
                if address is None:
                    label = LINK_LABEL.match(source, at)
                    end = label.end() if label else at
                    name = label[1] if label else ""
                    # `[text][]` and `[text]` name themselves, unless a bracket was opened inside.
                    if not name and opened == newest:
                        name = source[opened + 1 + image:start]
                    address = refs.get(label_key(name)) if refs else None
            if address is None:
                out.append(token)
                continue
            at = end
            drop_emphasis(marks[inner:], out)
            del marks[inner:]
            if image:
                del out[slot:]
            else:
                out[slot] = ""
                addresses.append(address)
                linked = opened
        else:
            before, after = source[start - 1:start] or " ", source[at:at + 1] or " "
            left = not after.isspace() and (
                not is_punctuation(after) or before.isspace() or is_punctuation(before)
            )
            right = not before.isspace() and (
                not is_punctuation(before) or after.isspace() or is_punctuation(after)
            )
            opens, closes = left, right
            if token[0] == "_":  # inside a word it is part of the word
                opens = left and (not right or is_punctuation(before))
                closes = right and (not left or is_punctuation(after))
            if (opens or closes) and not token.startswith("~~~"):
                marks.append([len(out), token[0], len(token), opens, closes])
            out.append(token)
    drop_emphasis(marks, out)
    return "".join(out), addresses


def rendered_text(source: str, refs: dict[str, str] | None = None) -> str:
    """What a reader sees of `source`: no marks, tags, images or link addresses."""
    return read_inline(source, refs or {})[0]


def fold(text: str) -> str:
    """Accent-folded, lowercase, letters only. `Índice` and `Indice` are the same heading.

    Measured: without this, `docs/SETUP.md` of `solvelab/ferdinand@66346d4` was reported as having
    no index while carrying `## Índice` at line 10 — a correct document reproved, which is the one
    failure mode that gets a gate switched off.
    """
    stripped = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in stripped if unicodedata.category(c) != "Mn" and c.isalpha())


def lower(text: str) -> str:
    """Lowercase one character at a time, as GitHub does: `Σ` never becomes a final `ς`."""
    return "".join(map(str.lower, text))


def anchor_of(shown: str) -> str:
    """GitHub's anchor for a heading, from its rendered text and before the number of a repeated one.

    Calibrated against returned HTML, not against the rule text. Accents and vowel signs stay;
    stripping them would reprove a link that works. So does the hyphen of a space whose neighbour
    was dropped: `## 🚀 Deploy` is `#-deploy`.
    """
    return "".join(
        "-" if c == " " else c
        for c in lower(shown)
        if c in " -\u200c\u200d"
        or unicodedata.category(c) in ANCHOR_CATEGORIES
        or CIRCLED_LETTERS.match(c)
    )


def linked_anchors(page: Page, first: int, last: int) -> set[str]:
    """The anchors linked from the text between two lines, both excluded, in any form of link."""
    found = set()
    for n in range(bisect_left(page.texts, (first + 1,)), bisect_left(page.texts, (last,))):
        for address in read_inline(page.texts[n][1], page.refs)[1]:
            if address.startswith("#"):
                found.add(lower(unquote(address[1:])))
    return found


# ── The checks ────────────────────────────────────────────────────────────────


def check_index(path: str, page: Page) -> list[Finding]:
    """R1 — a long document carries an index, and the index covers every `##`.

    A README, or its mirror, is exempt: its contents are a closed list (#417).

    A document with no `##` is navigated through its `###`, and the index owes those instead: a
    350-line catalog made only of `###` passed here in silence (`docs/SIGNALS.md` of
    `solvelab/ferdinand`, #257).
    """
    if len(page.lines) <= INDEX_REQUIRED_ABOVE_LINES or README_OR_MIRROR.match(Path(path).name):
        return []

    hs = headings(page)
    # A page may carry two headings with an index name, such as `Contents` and a closing `Summary`.
    # The index is the one that links the most; only it owes no link to itself.
    index_names = {fold(h) for h in INDEX_HEADINGS}
    blocks = []
    for n, h in enumerate(hs):
        if h.level == 2 and fold(h.shown) in index_names:
            # Only the index block counts: from the index heading to the next heading of any level.
            # A link to the section from the body does not put it in the index, and counting the
            # whole document accepted an index missing a section the body happened to cite (#257).
            end = hs[n + 1].line if n + 1 < len(hs) else len(page.lines) + 1
            blocks.append((h, linked_anchors(page, h.line, end)))
    index, linked = max(blocks, key=lambda b: len(b[1]), default=(None, set()))

    # A heading with no text has nothing to list.
    others = [h for h in hs if h is not index and h.text]
    level_of_sections = 2 if any(h.level == 2 for h in others) else 3
    sections = [h for h in others if h.level == level_of_sections]
    if not sections:
        return []

    if index is None:
        return [
            Finding(
                path, 0, "R1", "%d lines and no index; a reader has no way in" % len(page.lines)
            )
        ]

    # The anchor is named: a repeated heading is `#setup-1`, and a link to `#setup` looks right.
    missing = ["%s (#%s)" % (h.text, h.anchor) for h in sections if h.anchor not in linked]
    if missing:
        return [
            Finding(
                path,
                index.line,
                "R1",
                "the index misses %d of %d sections: %s"
                % (len(missing), len(sections), ", ".join(missing[:5])),
            )
        ]
    return []


def check_cell_length(path: str, page: Page) -> list[Finding]:
    """R2 — a cell over the limit is prose, and prose does not fit a cell.

    Measured on what the reader sees: a long address behind a short link is not prose.
    """
    out = []
    for _, rows in page.tables:
        for line_no, row in rows:
            for cell in row:
                size = len(rendered_text(cell, page.refs))
                if size > MAX_CELL_CHARS:
                    out.append(
                        Finding(
                            path,
                            line_no,
                            "R2",
                            "cell of %d characters; the limit is %d — this is a section, not a row"
                            % (size, MAX_CELL_CHARS),
                        )
                    )
    return out


def check_option_table(path: str, page: Page) -> list[Finding]:
    """R3 — past the threshold, a catalog is navigated, not scanned.

    Counted per table AND per document. A per-table threshold alone is evaded by splitting one
    catalog across many small tables, which leaves every option without an anchor just the same —
    measured on `docs/REFERENCE.md` of `solvelab/ferdinand@66346d4`, where 101 options spread over
    per-group tables scored zero against the per-table rule.
    """
    out = []
    total = 0
    anchored = any(OPTION_NAME.match(h.text) for h in headings(page))
    for start, rows in page.tables:
        options = [cells for _, cells in rows[1:] if cells and OPTION_NAME.match(cells[0])]
        total += len(options)
        if len(options) > MAX_OPTION_TABLE_ROWS:
            out.append(
                Finding(
                    path,
                    start,
                    "R3",
                    "%d option rows in one table; above %d this becomes an index plus one section "
                    "per option, so each one gets an anchor" % (len(options), MAX_OPTION_TABLE_ROWS),
                )
            )
    if total > MAX_OPTION_TABLE_ROWS and not anchored:
        out.append(
            Finding(
                path,
                0,
                "R3",
                "%d options in tables across this document and not one section heading, so none has "
                "an anchor; above %d the catalog is navigated, not scanned"
                % (total, MAX_OPTION_TABLE_ROWS),
            )
        )
    return out


def check_anatomy(path: str, page: Page) -> list[Finding]:
    """R4 — an option section repeats the same fields in the same order, or it is six documents."""
    out = []
    hs = headings(page)
    for idx, h in enumerate(hs):
        if h.level != 4 or not OPTION_NAME.match(h.text):
            continue
        line_no = h.line
        end = hs[idx + 1].line - 1 if idx + 1 < len(hs) else len(page.lines)
        body = [l for l in page.lines[line_no:end] if l.strip()]
        if not body:
            out.append(Finding(path, line_no, "R4", "option entry with no body"))
            continue
        facts = body[0]
        # The Portuguese set first: a line carrying any of it is judged on it alone. The English set
        # is read only for a line with none, so no line that passed before #417 fails now.
        present: list[str] = []
        for names in ANATOMY_FIELD_SETS:
            present = [f for f in names if "**%s**" % f in facts]
            if present:
                break
        if not present:
            expected = " or ".join(
                " · ".join("**%s**" % f for f in names) for names in ANATOMY_FIELD_SETS
            )
            out.append(
                Finding(
                    path,
                    line_no,
                    "R4",
                    "no facts line under the option; expected %s in this order" % expected,
                )
            )
            continue
        positions = [facts.index("**%s**" % f) for f in present]
        if positions != sorted(positions):
            out.append(
                Finding(
                    path, line_no, "R4", "facts out of order: %s" % " · ".join(present)
                )
            )
    return out


def check_long_section(path: str, page: Page) -> list[Finding]:
    """R6 — reports, never judges. A long parent with many children is where the tree lies."""
    out = []
    hs = [(h.line, h.level) for h in headings(page) if h.level <= 3]
    for idx, (line_no, level) in enumerate(hs):
        if level != 2:
            continue
        end = len(page.lines)
        children = 0
        for later in range(idx + 1, len(hs)):
            next_no, next_level = hs[later]
            if next_level <= 2:
                end = next_no - 1
                break
            children += 1
        size = end - line_no
        if size > LONG_SECTION_LINES and children >= 4:
            out.append(
                Finding(
                    path,
                    line_no,
                    "R6",
                    "%d lines and %d subsections — review whether all %d belong to this parent "
                    "(reported, not failed)" % (size, children, children),
                )
            )
    return out


def check_alerts(path: str, page: Page) -> list[Finding]:
    """R7 — an alert type GitHub does not know renders as a plain quote, silently."""
    out = []
    for line_no, kind in page.alerts:
        if kind.upper() not in GFM_ALERTS:
            out.append(
                Finding(
                    path,
                    line_no,
                    "R7",
                    "unknown alert type %r; GitHub renders only %s and shows the rest as a plain "
                    "blockquote" % (kind, ", ".join(GFM_ALERTS)),
                )
            )
    return out


def readme_tree(name: str) -> str:
    """The language tree a README links: `en` for `README.md`, `pt-BR` for `README.pt-BR.md`."""
    parts = name.split(".")
    return parts[1] if len(parts) == 3 else "en"


def owner_of(heading: str, tree: str) -> str:
    """The document a README section belongs to, by its heading's words, or that the map has none."""
    stripped = unicodedata.normalize("NFD", heading.lower())
    words = "".join(c for c in stripped if unicodedata.category(c) != "Mn")
    words = " ".join(re.findall(r"[a-z]+", words))
    for keys, owner in README_SECTION_OWNERS:
        if any(re.search(r"\b" + re.escape(k), words) for k in keys):
            return owner.replace("<tree>", tree)
    return "no slot in the map: declare a page in the index, or cut it"


def check_readme_budget(path: str, page: Page) -> list[Finding]:
    """R8 — a README over the budget, with its longest sections and where each one goes.

    Lines are counted the way R1 counts them. Sections are the `##` (or, with none, the `###`, as in
    R1), each from its heading to the next heading of the same or a higher level.
    """
    name = Path(path).name
    if not README_NAME.match(name) or len(page.lines) <= README_MAX_LINES:
        return []

    hs = headings(page)
    level = 2 if any(h.level == 2 for h in hs) else 3
    tops = [(h.line, h.level, h.text) for h in hs if h.level <= level]
    sizes = []
    for idx, (line_no, lv, text) in enumerate(tops):
        if lv == level:
            end = tops[idx + 1][0] if idx + 1 < len(tops) else len(page.lines) + 1
            sizes.append((end - line_no, text))
    longest = sorted(sizes, key=lambda s: -s[0])[:README_SECTIONS_NAMED]
    tree = readme_tree(name)
    named = "; ".join(
        "'%s' %d lines -> %s" % (text, size, owner_of(text, tree)) for size, text in longest
    )
    return [
        Finding(
            path,
            0,
            "R8",
            "%d lines; the README budget is %d. Longest sections: %s"
            % (len(page.lines), README_MAX_LINES, named or "none, the README has no sections"),
        )
    ]


CHECKS = {
    "R1": check_index,
    "R2": check_cell_length,
    "R3": check_option_table,
    "R4": check_anatomy,
    "R6": check_long_section,
    "R7": check_alerts,
    "R8": check_readme_budget,
}


def diagnostic(message: str) -> None:
    print("check-doc-structure: %s" % message, file=sys.stderr)


def pages_under(folder: Path) -> tuple[list[Path], int]:
    """Every `*.md` file under `folder`, and how many folders could not be listed.

    `Path.rglob` skips a folder it cannot list and says nothing, and returns a folder that is named
    like a page. A link that points nowhere is not a page.
    """
    found: list[Path] = []
    unlisted = 0
    todo = [str(folder)]
    while todo:
        try:
            entries = list(os.scandir(todo.pop()))
        except OSError as error:
            unlisted += 1
            diagnostic("cannot list %s: %s" % (error.filename, error.strerror))
            continue
        for entry in entries:
            if entry.is_dir(follow_symlinks=False):
                todo.append(entry.path)
            elif entry.name.endswith(".md") and (
                entry.is_file(follow_symlinks=False) or os.path.isfile(entry.path)
            ):
                found.append(Path(entry.path))
    return sorted(found), unlisted


def scan(path: Path, rules: list[str]) -> list[Finding]:
    data = path.read_bytes()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("utf-8-sig", "replace")
        diagnostic("%s is not UTF-8; what could not be decoded was not judged" % path)
    page = read_blocks(text)
    out: list[Finding] = []
    for rule in rules:
        out.extend(CHECKS[rule](str(path), page))
    return sorted(out, key=lambda f: (f.path, f.line, f.rule))


# ── Self-test ─────────────────────────────────────────────────────────────────

#: One injected defect per implemented check, plus one per field miss. A check that stops firing
#: fails here. `scripts/validate-skills.py` never opens a `.py` under references/, so the CI step that
#: runs `--selftest` is the only gate over this script (#257).
SELFTEST_CASES = {
    "R1": "# T\n\n## A\n\n" + "x\n" * 120,
    # Field misses from `solvelab/ferdinand#583`, each injected before its fix (#257).
    # A catalog made only of `###` owes its index too (`docs/SIGNALS.md`, 350 lines).
    "R1-h3-only": "# T\n\n### A\n\n### B\n\n" + "x\n" * 120,
    # A section cited in the body is not indexed: only the index block counts.
    "R1-body-link": "# T\n\n## Index\n\n- [A](#a)\n\n## A\n\nsee [B](#b)\n\n## B\n\n"
    + "x\n" * 120,
    # Only the README and its mirrors are exempt; a look-alike name is another page (#417).
    "R1-readme-lookalike": "# T\n\n## A\n\n" + "x\n" * 120,
    "R2": "# T\n\n| a | b |\n|---|---|\n| `X` | %s |\n" % ("y" * 130),
    # `\|` is text inside the cell; GitHub renders it as one cell (`docs/DEPLOYMENT.md:112`).
    "R2-escaped-pipe": "# T\n\n| a | b |\n|---|---|\n| `X` | %s \\| %s |\n" % ("y" * 70, "z" * 70),
    "R3": "# T\n\n| v | d |\n|---|---|\n"
    + "".join("| `VAR_%02d` | d |\n" % i for i in range(30)),
    # the per-document arm: many small tables, none over the per-table threshold
    "R3-spread": "# T\n"
    + "".join(
        "\n## G%d\n\n| v | d |\n|---|---|\n" % g
        + "".join("| `V%d_%02d` | d |\n" % (g, i) for i in range(10))
        for g in range(4)
    ),
    "R4": "# T\n\n#### `SOME_VAR`\n\nno facts line here\n",
    "R4-en-order": "# T\n\n#### `SOME_VAR`\n\n**Default** `1` · **Type** port\n",
    "R4-pt-order": "# T\n\n#### `SOME_VAR`\n\n**Padrão** `1` · **Tipo** port\n",
    "R4-mixed-swapped": "# T\n\n#### `SOME_VAR`\n\n**Padrão** `1` · **Tipo** port · **Range** `1`-`2`\n",
    "R6": "# T\n\n## Parent\n\n"
    + "".join("### Child %d\n\n%s\n" % (i, "x\n" * 25) for i in range(4)),
    "R7": "# T\n\n> [!DANGER]\n> not a GitHub type\n",
    # One line over the budget, and the same for the mirror (#397).
    "R8": "# T\n\n## Configuration\n\n" + "x\n" * (README_MAX_LINES - 3),
    "R8-mirror": "# T\n\n## Configuração\n\n" + "x\n" * (README_MAX_LINES - 3),
    # Markdown read the way GitHub reads it (#431). Each page hid its defect from the old reader.
    # Four spaces make indented code, not a fence that hides the rest of the page.
    "R7-fence-indented-by-4": "Text.\n\n    ```\n\n> [!DANGER]\n",
    # A fence opened on a list item's line closes there, instead of opening a second one.
    "R7-fence-on-list-line": "- ```\n  code\n  ```\n\n> [!DANGER]\n",
    # What follows a block that closed is read again.
    "R7-after-fence": "```\nx\n```\n\n> [!DANGER]\n",
    "R7-after-comment": "<!--\n-->\n\n> [!DANGER]\n",
    "R7-after-one-line-comment": "<!-- a -->\n\n> [!DANGER]\n",
    # A page that opens with a rule has no front matter.
    "R7-opens-with-rule": "---\n\n> [!DANGER]\n\n---\n",
    # A backtick in the info string makes it inline code.
    "R7-inline-triple-backtick": "```x``` runs.\n\n> [!DANGER]\n",
    # A heading may be indented by up to three spaces.
    "R1-heading-indented": "   ## A\n\n" + "x\n" * 120,
    # The byte order mark does not hide the first heading.
    "R1-byte-order-mark": "\ufeff## A\n\n" + "x\n" * 120,
    # The second `## Setup` is `#setup-1`.
    "R1-repeated-first-only": "## Index\n\n- [S](#setup)\n\n## Setup\n\n## Setup\n\n" + "x\n" * 120,
    # Only the heading used as the index is exempt, not every heading with an index name.
    "R1-index-named-section": "## Contents\n\n- [S](#setup)\n\n## Setup\n\n## Summary\n\n"
    + "x\n" * 120,
    "R2-no-outer-pipes": "a | b\n--|--\nx | %s\n" % ("y" * 130),
    "R2-table-in-quote": "> | a |\n> |---|\n> | %s |\n" % ("y" * 130),
    "R7-alert-hyphen": "> [!SEE-ALSO]\n",
    "R7-alert-space": "> [!SEE ALSO]\n",
    "R7-alert-accent": "> [!ATENÇÃO]\n",
    # One table over the threshold is reported even when an option has its section.
    "R3-one-table": "| v |\n|---|\n" + "".join("| `V%02d` |\n" % i for i in range(30)) + "\n### `V00`\n",
}

#: A case whose file name matters is written under that name; every other case is `case-<key>.md`.
SELFTEST_FILE_NAMES = {
    "R8": "README.md",
    "R8-mirror": "README.pt-BR.md",
    "R1-readme-lookalike": "README.api.md",
}

#: What an injected finding must also say: the owner R8 reads from the heading, in the README's tree.
SELFTEST_MESSAGES = {"R8": "-> docs/en/SETUP.md", "R8-mirror": "-> docs/pt-BR/SETUP.md"}

#: Documents at a boundary that must NOT fire their rule: (file name, body). A check firing on one of
#: them has moved its threshold (#397).
SELFTEST_SILENT = {
    # A long README owes no index, and neither does its mirror (#417).
    "R1-readme": ("README.md", "# T\n\n## A\n\n" + "x\n" * 120),
    "R1-readme-mirror": ("README.pt-BR.md", "# T\n\n## A\n\n" + "x\n" * 120),
    # A mixed line is judged on its Portuguese fields, which are in order here (#417).
    "R4-mixed": ("GUIDE.md", "# T\n\n#### `A_VAR`\n\n**Tipo** port · **Default** `1`\n"),
    "R4-english": (
        "GUIDE.md",
        "# T\n\n#### `A_VAR`\n\n**Type** port · **Default** `1` · **Range** `1`-`2` · **Reload** no\n",
    ),
    "R8-under": ("README.md", "# T\n\n## A\n\n" + "x\n" * (README_MAX_LINES - 5)),
    "R8-at": ("README.md", "# T\n\n## A\n\n" + "x\n" * (README_MAX_LINES - 4)),
    "R8-not-a-readme": ("GUIDE.md", "# T\n\n## A\n\n" + "x\n" * (README_MAX_LINES - 3)),
    # What GitHub does not render as content, or renders differently (#431).
    # A fence closes only on its own character, at least as long as the one that opened it.
    "R7-fence-in-longer-fence": ("GUIDE.md", "````\n```\n> [!DANGER]\n````\n"),
    "R7-fence-of-other-kind": ("GUIDE.md", "```\n~~~\n> [!DANGER]\n```\n"),
    "R7-html-comment": ("GUIDE.md", "<!--\n> [!DANGER]\n-->\n"),
    "R7-indented-code": ("GUIDE.md", "Text.\n\n    > [!DANGER]\n"),
    "R7-fence-in-quote": ("GUIDE.md", "> ```\n> [!DANGER]\n> ```\n"),
    "R7-fence-in-quote-content": ("GUIDE.md", "> ```\n>\n> > [!DANGER]\n> ```\n"),
    "R7-fence-on-list-line-content": ("GUIDE.md", "- ```\n  a\n\n  > [!DANGER]\n  ```\n"),
    # A YAML comment in the front matter is not a section.
    "R1-front-matter": (
        "GUIDE.md",
        "---\ntitle: T\n## note\n---\n\n## Index\n\n- [A](#a)\n\n## A\n\n" + "x\n" * 120,
    ),
    "R1-closing-hashes": ("GUIDE.md", "## Index\n\n- [A](#a)\n\n## A ##\n\n" + "x\n" * 120),
    # U+2028 does not end a Markdown line.
    "R7-line-separator": ("GUIDE.md", "text\u2028> [!DANGER]\n"),
    "R1-link-title": ("GUIDE.md", '## Index\n\n- [A](#a "T")\n\n## A\n\n' + "x\n" * 120),
    "R1-percent-encoded-link": (
        "GUIDE.md",
        "## Index\n\n- [C](#caf%C3%A9)\n\n## Café\n\n" + "x\n" * 120,
    ),
    "R1-reference-link": (
        "GUIDE.md",
        "## Index\n\n- [A][r]\n\n[r]: #a\n\n## A\n\n" + "x\n" * 120,
    ),
    # The anchor comes from the text a reader sees.
    "R1-emphasis-in-heading": (
        "GUIDE.md",
        "## Index\n\n- [S](#setup)\n\n## _Setup_\n\n" + "x\n" * 120,
    ),
    "R1-html-in-heading": (
        "GUIDE.md",
        '## Index\n\n- [S](#setup)\n\n## <a name="i"></a>Setup\n\n' + "x\n" * 120,
    ),
    # Vowel signs stay in the anchor.
    "R1-combining-marks": (
        "GUIDE.md",
        "## Index\n\n- [H](#हिन्दी)\n\n## हिन्दी\n\n" + "x\n" * 120,
    ),
    # No delimiter row, no table.
    "R2-pipes-no-delimiter": ("GUIDE.md", "| %s |\n" % ("y" * 130)),
    # A link counts by its text, not by its address.
    "R2-link-address": (
        "GUIDE.md",
        "| a |\n|---|\n| [s](https://example.com/%s) |\n" % ("p/" * 70),
    ),
    # The header is not an option, even in code style.
    "R3-header": (
        "GUIDE.md",
        "| `NAME` | d |\n|---|---|\n" + "".join("| `V%02d` | d |\n" % i for i in range(25)),
    ),
    # An option section has an anchor at any heading level.
    "R3-level-3-sections": (
        "GUIDE.md",
        "".join(
            "| v |\n|---|\n" + "".join("| `V%d_%02d` |\n" % (g, i) for i in range(13)) + "\n"
            for g in range(2)
        )
        + "### `V0_00`\n",
    ),
    # A level-1 heading ends a `##` section.
    "R6-level-1-ends-section": (
        "GUIDE.md",
        "## Setup\n\n# Two\n\n" + "".join("### C%d\n\n%s" % (i, "x\n" * 25) for i in range(4)),
    ),
    "R6-lines-stop-at-level-1": (
        "GUIDE.md",
        "## A\n\n" + "### C\n\n" * 4 + "# B\n\n" + "x\n" * 100,
    ),
    # An alert marker counts only on the first line of a quote, and a link is no marker.
    "R7-link-in-quote": ("GUIDE.md", "> [!a](x)\n"),
    "R7-marker-mid-quote": ("GUIDE.md", "> Text\n> [!DANGER] is not used.\n"),
    # `#setup-1` is the second heading of that name, here the only `##` one.
    "R1-repeated-second-linked": (
        "GUIDE.md",
        "## Index\n\n- [S](#setup-1)\n\n### Setup\n\n## Setup\n\n" + "x\n" * 120,
    ),
    # A heading in a quote takes a number and opens no section.
    "R1-heading-in-quote": (
        "GUIDE.md",
        "> ## A\n\n## Index\n\n- [A](#a-1)\n\n## A\n\n" + "x\n" * 120,
    ),
    # The index is the heading that links the most, not the first one that links.
    "R1-summary-before-contents": (
        "GUIDE.md",
        "## Summary\n\nSee [A](#a).\n\n## Contents\n\n- [S](#summary)\n- [A](#a)\n\n## A\n\n"
        + "x\n" * 120,
    ),
    "R1-link-in-nested-heading": (
        "GUIDE.md",
        "## Index\n\n- ### [Go to A](#a)\n\n## A\n\n" + "x\n" * 120,
    ),
    # The line after a definition is not always its title.
    "R1-definition-then-text": (
        "GUIDE.md",
        "## Index\n\n- [A][r]\n\n[r]: #a\n(see below) notes\n\n## A\n\n" + "x\n" * 120,
    ),
    "R1-unknown-entity": (
        "GUIDE.md",
        "## Index\n\n- [A](#copyright)\n\n## &copyright;\n\n" + "x\n" * 120,
    ),
    "R1-at-limit": ("GUIDE.md", "## A\n" + "x\n" * (INDEX_REQUIRED_ABOVE_LINES - 1)),
    # GitHub drops the cells past the header's.
    "R2-extra-cell": ("GUIDE.md", "| a |\n|---|\n| b | %s |\n" % ("y" * 130)),
    # Known limit, not a fix: a field that does not apply is omitted, so a missing one passes.
    # The old script was silent here too.
    "R4-omitted-field": ("GUIDE.md", "#### `A_VAR`\n\n**Tipo** port\n"),
}

#: A document that violates nothing implemented here. A check firing on it is a false positive.
SELFTEST_CLEAN = (
    "# T\n\n## Index\n\n- [Group](#group)\n\n## Group\n\n"
    "| v | d |\n|---|---|\n| `A_VAR` | short |\n\n"
    "#### `A_VAR`\n\n**Tipo** port · **Padrão** `1` · **Faixa** `1`-`2` · **Recarrega** no\n\n"
    "Does one thing.\n\n> [!NOTE]\n> Fine.\n"
)


#: A `##` over the R6 threshold with four subsections, and nothing else to report (#431).
SELFTEST_LONG_PARENT = "## P\n\n" + "".join("### C%d\n\n%s" % (i, "x\n" * 19) for i in range(4))

#: What only `main` decides, on a folder of files (#431): (files, exit code, text in the output).
SELFTEST_COMMANDS = {
    "report-only-exit": ({"p.md": SELFTEST_LONG_PARENT.encode()}, 0, "[R6]"),
    "report-and-failure-exit": (
        {"p.md": (SELFTEST_LONG_PARENT + "\n> [!DANGER]\n").encode()},
        1,
        "[R7]",
    ),
    # A folder named like a page is walked, not read.
    "folder-named-like-page": ({"guide.md/intro.md": b"# T\n"}, 0, "in 1 file(s)"),
    "not-utf-8": ({"p.md": b"# T\n\xff\n"}, 0, "p.md is not UTF-8"),
}


def selftest() -> int:
    import contextlib
    import io
    import tempfile

    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        for case, body in SELFTEST_CASES.items():
            rule = case.split("-")[0]
            p = Path(tmp) / case / SELFTEST_FILE_NAMES.get(case, "case-%s.md" % case)
            p.parent.mkdir()
            p.write_text(body, encoding="utf-8")
            found = scan(p, [rule])
            if rule not in [f.rule for f in found]:
                failures.append("%s did not fire on its own injected defect" % case)
            elif case in SELFTEST_MESSAGES and not any(
                SELFTEST_MESSAGES[case] in f.message for f in found
            ):
                failures.append(
                    "%s fired without naming %r" % (case, SELFTEST_MESSAGES[case])
                )

        for case, (name, body) in SELFTEST_SILENT.items():
            rule = case.split("-")[0]
            p = Path(tmp) / case / name
            p.parent.mkdir()
            p.write_text(body, encoding="utf-8")
            noise = [f.render() for f in scan(p, [rule]) if f.rule == rule]
            if noise:
                failures.append("boundary case %s reproved: %s" % (case, "; ".join(noise)))

        clean = Path(tmp) / "clean.md"
        clean.write_text(SELFTEST_CLEAN, encoding="utf-8")
        noise = [f.render() for f in scan(clean, sorted(CHECKS))]
        if noise:
            failures.append("clean document reproved: %s" % "; ".join(noise))

        for case, (files, code, text) in SELFTEST_COMMANDS.items():
            folder = Path(tmp) / case
            for name, data in files.items():
                (folder / name).parent.mkdir(parents=True, exist_ok=True)
                (folder / name).write_bytes(data)
            output = io.StringIO()
            try:
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    got = main([str(folder)])
            except Exception as error:  # a traceback is the failure under test
                failures.append("command case %s raised %s" % (case, type(error).__name__))
                continue
            if got != code or text not in output.getvalue():
                failures.append("command case %s returned %d, expected %d with %r" % (case, got, code, text))

        # What cannot be read is said, and fails the run. Root reads everything.
        for name in ("p.md", "folder"):
            locked = Path(tmp) / ("locked-" + name) / name
            locked.parent.mkdir()
            locked.mkdir() if name == "folder" else locked.write_text("# T\n", encoding="utf-8")
            locked.chmod(0)
            if not os.access(locked, os.R_OK):
                output = io.StringIO()
                with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                    got = main([str(locked.parent)])
                if got != 2 or "cannot" not in output.getvalue():
                    failures.append("command case unread-%s returned %d, expected 2" % (name, got))
            locked.chmod(0o700)

    for line in failures:
        print("selftest: %s" % line, file=sys.stderr)
    missed = [f for f in failures if "did not fire" in f or "without naming" in f]
    loud = [f for f in failures if f.startswith("boundary")]
    broken = [f for f in failures if f.startswith("command")]
    print(
        "selftest: %d/%d injected defects detected; %d/%d boundary cases silent; clean document %s; "
        "%d/%d command-line cases"
        % (len(SELFTEST_CASES) - len(missed), len(SELFTEST_CASES),
           len(SELFTEST_SILENT) - len(loud), len(SELFTEST_SILENT),
           "silent" if not any(f.startswith("clean") for f in failures) else "REPROVED",
           len(SELFTEST_COMMANDS) - len(broken), len(SELFTEST_COMMANDS))
    )
    return 1 if failures else 0


# ── CLI ───────────────────────────────────────────────────────────────────────


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description=__doc__.splitlines()[0],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("paths", nargs="*", help="markdown files, or directories to walk for *.md")
    ap.add_argument("--rules", help="comma-separated subset, e.g. R1,R2 (default: all implemented)")
    ap.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="skip paths matching this glob; repeatable. For records nobody navigates (spikes, ADRs)",
    )
    ap.add_argument("--list", action="store_true", help="print the implemented rules and exit")
    ap.add_argument("--selftest", action="store_true", help="prove every check still fires")
    args = ap.parse_args(argv)

    if args.list:
        for rule in sorted(RULES):
            state = "implemented" if rule in CHECKS else "review-only"
            print("%s  %-12s %s" % (rule, state, RULES[rule]))
        return 0

    if args.selftest:
        return selftest()

    if not args.paths:
        ap.error("no paths given; pass files or a directory, or use --selftest")

    rules = sorted(CHECKS)
    if args.rules:
        rules = [r.strip().upper() for r in args.rules.split(",")]
        unknown = [r for r in rules if r not in CHECKS]
        if unknown:
            ap.error("unknown or unimplemented rule(s): %s" % ", ".join(unknown))

    files: list[Path] = []
    unread = 0
    for raw in args.paths:
        p = Path(raw)
        if os.path.isdir(p):
            pages, unlisted = pages_under(p)
            files.extend(pages)
            unread += unlisted
        elif os.path.isfile(p):
            files.append(p)
        else:
            diagnostic("no such path: %s" % raw)
            return 2

    if args.exclude:
        import fnmatch

        files = [
            f
            for f in files
            if not any(fnmatch.fnmatch(str(f), g) or fnmatch.fnmatch(str(f), "*/" + g) for g in args.exclude)
        ]

    findings: list[Finding] = []
    read = 0
    for f in files:
        try:
            findings.extend(scan(f, rules))
            read += 1
        except OSError as error:
            unread += 1
            diagnostic("cannot read %s: %s" % (f, error.strerror))

    for finding in findings:
        print(finding.render())
    print(
        "findings: %d in %d file(s); rules run: %s"
        % (len(findings), read, ",".join(rules))
    )
    failed = any(f.rule not in REPORT_ONLY for f in findings)
    return 2 if unread else 1 if failed else 0


if __name__ == "__main__":
    # A finding quotes the page and its path: neither may stop the run on a narrow output encoding.
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    sys.exit(main())
