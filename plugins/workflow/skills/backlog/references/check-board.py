#!/usr/bin/env python3
"""Compare a GitHub Project board with the backlog board standard, say what differs, and correct what the API can.

    python3 check-board.py [--board OWNER/NUMBER]
    python3 check-board.py [--board OWNER/NUMBER] --apply [--approve CODE]
    python3 check-board.py --selftest

Without `--board` the board is the one in the `backlog` skill's config (schema:
skills/backlog/references/backlog-config.md), found as move-card.py finds it. With `--board` that board
is checked; the config's column and field names apply only when a config loads and names the same board,
and a missing or broken config is not an error. The standard is data: board-standard.json, beside this file.

Each deviation has a level. `broken`: a column, field or automation the skills or the automatic moves
depend on is missing or off. `different`: it only affects reading (a view, the description, the README,
the order of the columns, an extra column, the Size options). Extras the standard does not ask for (views,
fields, automations, visible fields) are never a deviation. Column and field names renamed in the config
are respected, inside the filters of the views too. When several views have the name of a standard one,
the one with the fewest differences is judged.

The second line of the report counts the cards: open ones in the in-progress or review column for more than
`stalled_after_days` (in the standard), and closed issues outside Done. Both are listed, oldest first, with the
time since the Status value of the card last changed. They are a warning: never a deviation, never in the exit
status. It reads up to 100 cards of each list and says so when there are more. Cards that cannot be read are
"not checked", never zero, and the rest of the report still stands.

The report ends with a fixed "check by eye" list, each item with where to click: what the API cannot
show is never approved. The order and grouping of a view are read, so a wrong one is a deviation; the order of
Delivered (Closed, newest first) is marked `by_hand` in the standard: compared, never written by --apply.

--apply corrects the board from those deviations, and from no other description of the standard. The first
call writes nothing: it prints the changes, what is left for the screen, the views it keeps and a code.
Only `--apply --approve CODE` writes, and only when the board and the list are still the ones the code
was made from. Before the first write it saves a copy of the board and of the values of its cards in
${XDG_STATE_HOME:-~/.local/state}/ai-skills/boards/ and, after the last, reads the cards again.
It never deletes a view, a field, a column or a card, and never changes the options of a field that exists.
A view still as a previous standard left it (`previous_views`) gets only its new filter, so its order stays.
`board_standard: off` makes --apply behave as the check does.

EXIT STATUS (without --apply)
    0  in the standard
    1  out of the standard (the report lists each deviation)
    2  wrong usage, including a malformed --board
    3  not checked: no config, `board_standard: off`, no network, board not found, an answer cut by
       pagination, the standard file or move-card.py missing. Nothing is claimed about the board.

EXIT STATUS (with --apply)
    0  nothing (left) that the API can correct
    1  the list was shown and waits for approval, or the code is stale; nothing was written
    2  wrong usage, including --approve without --apply
    3  not checked or cannot start: board or cards not read, copy not saved, the token cannot update the
       board; nothing was written
    4  applied in part: a change was refused, the run was interrupted, the result could not be read back,
       a card differs or the cards could not be compared

WHAT IT DOES NOT COVER
    - What the API does not return (see the "check by eye" list printed in every report).
    - Moving, closing or commenting on a card, and cards that wait in Backlog or Ready. --apply lists no cards.
    - A view that shows the right cards and differs only in sort, grouping, column field or visible fields: it goes
      to the list for the screen, and a new view is never created for that alone.
    - Automations: the API cannot turn them on.
    - The sort and grouping of a view can lag behind a change made on the screen; those deviations say so.
    - A board with more than 50 fields, views or automations is not checked, never approved from a part.
    - The config reader is move-card.py's: the subset of YAML the schema uses.

Without an approved --apply it writes nothing to GitHub. `--selftest` runs without network.
"""

import argparse
import copy
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

IN_STANDARD, OUT, USAGE, NOT_CHECKED, PARTIAL = 0, 1, 2, 3, 4
HERE = Path(__file__).resolve()
STANDARD_PATH = HERE.with_name("board-standard.json")
MOVER_PATH = HERE.parents[2] / "execute-backlog" / "references" / "move-card.py"
LAG = "the API may lag a few seconds behind a change made on the screen; ask again"
BY_HAND = {"sort", "grouping", "columns by", "visible fields"}  # on a view that is not GitHub's original one
UNFINISHED = " (unfinished)"

QUERY = """query($owner:String!,$number:Int!){
repositoryOwner(login:$owner){__typename ... on ProjectV2Owner{projectV2(number:$number){
id viewerCanUpdate url title shortDescription readme
fields(first:50){totalCount nodes{__typename ... on ProjectV2FieldCommon{id databaseId name dataType}
 ... on ProjectV2SingleSelectField{options{name}}}}
views(first:50){totalCount nodes{id number name layout filter
 fields(first:50){totalCount nodes{... on ProjectV2FieldCommon{name}}}
 sortByFields(first:10){totalCount nodes{direction field{... on ProjectV2FieldCommon{name}}}}
 groupByFields(first:10){totalCount nodes{... on ProjectV2FieldCommon{name}}}
 verticalGroupByFields(first:10){totalCount nodes{... on ProjectV2FieldCommon{name}}}}}
workflows(first:50){totalCount nodes{name enabled}}
}}}}"""

ORG_QUERY = """query($owner:String!){organization(login:$owner){issueFields(first:50){nodes{__typename
... on IssueFieldCommon{name} ... on IssueFieldSingleSelect{id} ... on IssueFieldNumber{id}}}}}"""

CARDS_QUERY = """query($project:ID!,$after:String){node(id:$project){... on ProjectV2{items(first:100,after:$after){
totalCount pageInfo{hasNextPage endCursor} nodes{id
content{... on Issue{url} ... on PullRequest{url} ... on DraftIssue{title}}
fieldValues(first:50){totalCount nodes{__typename
... on ProjectV2ItemFieldTextValue{text field{...F}} ... on ProjectV2ItemFieldNumberValue{number field{...F}}
... on ProjectV2ItemFieldDateValue{date field{...F}}
... on ProjectV2ItemFieldSingleSelectValue{option:name field{...F}}
... on ProjectV2ItemFieldIterationValue{iteration:title field{...F}}
... on ProjectV2ItemFieldMultiSelectValue{multi:value field{...F}}
... on ProjectV2ItemIssueFieldValue{field{...F} issueFieldValue{... on IssueFieldDateValue{issueDate:value}
 ... on IssueFieldSingleSelectValue{issueOption:value} ... on IssueFieldNumberValue{issueNumber:value}
 ... on IssueFieldTextValue{issueText:value} ... on IssueFieldMultiSelectValue{issueMulti:value}}}}}}}}}}
fragment F on ProjectV2FieldCommon{name}"""

WORK_QUERY = """query($project:ID!,$field:String!,$known:String!,$open:String!,$closed:String!){node(id:$project){
... on ProjectV2{all:items(first:1){totalCount} known:items(first:1,query:$known){totalCount}
stalled:items(first:100,query:$open){...L} closed_outside_done:items(first:100,query:$closed){...L}}}}
fragment L on ProjectV2ItemConnection{totalCount nodes{
content{__typename ... on Issue{title url} ... on PullRequest{title url} ... on DraftIssue{title}}
fieldValueByName(name:$field){... on ProjectV2ItemFieldSingleSelectValue{name updatedAt}}}}"""

VIEW_SHOWS = "projectV2View{name layout filter fields(first:50){totalCount nodes{... on ProjectV2FieldCommon{name}}}}"
MUTATIONS = {
    "link": "mutation($input:CreateProjectV2IssueFieldInput!){createProjectV2IssueField(input:$input)"
            "{projectV2Field{... on ProjectV2FieldCommon{name dataType}}}}",
    "create": "mutation($input:CreateProjectV2FieldInput!){createProjectV2Field(input:$input)"
              "{projectV2Field{... on ProjectV2FieldCommon{name dataType}}}}",
    "view": "mutation($input:UpdateProjectV2ViewInput!){updateProjectV2View(input:$input){" + VIEW_SHOWS + "}}",
    "text": "mutation($input:UpdateProjectV2Input!){updateProjectV2(input:$input){projectV2{shortDescription readme}}}",
}
LAYOUT_REST = {"BOARD_LAYOUT": "board", "TABLE_LAYOUT": "table"}
GH_TIMEOUT = 30

_mover = None


class BoardError(Exception):
    """No answer, or an answer that cannot be trusted: the board was not checked, or a write is not known."""


class Refused(Exception):
    """GitHub answered, and the answer was no."""


def classify(returncode: int, stdout: str, stderr: str):
    """The parsed JSON answer of one `gh api` call; Refused when GitHub said no, BoardError when it did not answer."""
    detail = (stderr.strip().splitlines() or ["no detail"])[0]
    try:
        data = json.loads(stdout)
    except ValueError:
        data = None
    errors = data.get("errors") if isinstance(data, dict) else None
    # only what GitHub says about a failure is searched: a README that mentions "abuse" is not a failure
    said = [stderr]
    if isinstance(errors, list):
        said += [f'{(e or {}).get("type")} {(e or {}).get("message")}' for e in errors if isinstance(e, dict)]
    if isinstance(data, dict) and (returncode or errors):
        said += [str(data.get("message")), "http " + str(data.get("status"))]
    text = " ".join(said).lower()
    if "rate limit" in text or "rate_limit" in text or "abuse" in text:
        raise BoardError("GitHub's request limit was reached")
    if (returncode or errors) and re.search(r"http (5\d\d|401)\b", text):
        raise BoardError("GitHub did not accept or answer the request: " + detail)
    if not isinstance(data, dict):
        raise BoardError("gh answered something unreadable: " + detail)
    if isinstance(errors, list) and errors:
        raise Refused(str((errors[0] or {}).get("message") or errors[0]))
    if returncode and "message" in data:
        more = f" ({json.dumps(errors, sort_keys=True)})" if errors else ""
        raise Refused(str(data["message"]) + more)
    if returncode:
        raise BoardError("gh failed: " + detail)
    return data


def real_post(path: str, body: dict) -> dict:
    """One write or read through gh, body as JSON on stdin: `graphql` or a REST path (POST)."""
    args = ["gh", "api", "graphql", "--input", "-"]
    if path != "graphql":
        args = ["gh", "api", "-X", "POST", path, "--input", "-"]
    try:
        done = subprocess.run(args, input=json.dumps(body), capture_output=True, text=True, timeout=GH_TIMEOUT)
    except FileNotFoundError:
        raise BoardError("gh is not installed") from None
    except subprocess.TimeoutExpired:
        raise BoardError(f"gh did not answer in {GH_TIMEOUT}s") from None
    data = classify(done.returncode, done.stdout, done.stderr)
    if path != "graphql":
        return data
    if not isinstance(data.get("data"), dict):
        raise BoardError("gh returned no data")
    return data["data"]


def mover():
    """move-card.py, imported by path (its name has a hyphen); cached. BoardError when it is absent."""
    global _mover
    if _mover is None:
        try:
            spec = importlib.util.spec_from_file_location("move_card", MOVER_PATH)
            module = importlib.util.module_from_spec(spec)
            sys.dont_write_bytecode = True
            spec.loader.exec_module(module)
        except Exception:
            raise BoardError("the execute-backlog skill is not installed beside this one "
                             f"(expected {MOVER_PATH}); install the plugin that carries both") from None
        _mover = module
    return _mover


def load_standard() -> dict:
    try:
        return json.loads(STANDARD_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise BoardError(f"the standard file {STANDARD_PATH} cannot be read: {error}") from None


# ── names and filters ─────────────────────────────────────────────────────

def names_of(standard: dict, config: "dict | None") -> dict:
    """key -> the name this board uses: the standard's, unless the config renames it."""
    names = {item["key"]: item["name"] for item in standard["columns"] + standard["fields"]}
    if config:
        section = mover().section
        renamed = {**{k: section(config, "columns").get(k) for k in ("ready", "in_progress", "review")},
                   "default": section(config, "defaults").get("status"),
                   **{k: section(config, "fields").get(k) for k in ("status", "priority", "size", "estimate")}}
        names.update({k: str(v) for k, v in renamed.items() if v})
    return names


def quote(value: str) -> str:
    return f'"{value}"' if re.search(r"[\s,]", value) else value


def normal(text: "str | None") -> list:
    """A filter by meaning: case, term order, value order, spacing and quotes do not count."""
    terms = []
    for term in re.findall(r'(?:[^\s"]|"[^"]*")+', text or ""):
        sign = "-" if term.startswith("-") else ""
        qualifier, colon, rest = term.lstrip("-").partition(":")
        values = sorted(v.strip().strip('"').casefold() for v in re.findall(r'(?:[^,"]|"[^"]*")+', rest))
        terms.append((sign, qualifier.casefold(), tuple(values)))
    return sorted(terms)


# ── comparison ────────────────────────────────────────────────────────────

def nodes_of(connection) -> list:
    """The nodes of a connection; BoardError when it is cut short or holds a null: never judge a part."""
    if not isinstance(connection, dict) or not isinstance(connection.get("nodes"), list):
        raise BoardError("the answer lacks part of the board")
    nodes = connection["nodes"]
    if None in nodes or (connection.get("totalCount") or 0) > len(nodes):
        raise BoardError("the answer is cut short: some fields, views or automations are not visible "
                         "or are beyond the first 50")
    return nodes


def names_in(connection) -> list:
    return [(n or {}).get("name") or "" for n in nodes_of(connection)]


def view_differences(spec: dict, node: dict, names: dict, visible: list) -> list:
    """(aspect, expected, found) for each way the view departs from the standard."""
    out = []

    def name(ref):
        return names.get(ref, ref)

    def compare(aspect, expected, found):
        if [x.casefold() for x in expected] != [x.casefold() for x in found]:
            out.append((aspect, ", ".join(expected) or "none", ", ".join(found) or "none"))

    if node.get("layout") != spec["layout"]:
        out.append(("layout", spec["layout"], str(node.get("layout"))))
    rendered = spec["filter"].format_map({k: quote(v) for k, v in names.items()})
    if normal(rendered) != normal(node.get("filter")):
        out.append(("filter", rendered, node.get("filter") or "none"))
    if "sort" in spec:
        found = [f'{(n.get("field") or {}).get("name")} {n.get("direction")}'
                 for n in nodes_of(node.get("sortByFields"))]
        compare("sort", [f'{name(s["field"])} {s["direction"]}' for s in spec["sort"]], found)
    if "group" in spec:
        compare("grouping", [name(g) for g in spec["group"]], names_in(node.get("groupByFields")))
    if "columns" in spec:
        compare("columns by", [name(c) for c in spec["columns"]], names_in(node.get("verticalGroupByFields")))
    wanted = [name(f) for f in visible + spec.get("visible_extra", [])]
    present = {x.casefold() for x in names_in(node.get("fields"))}
    missing = [f for f in wanted if f.casefold() not in present]
    if missing:
        out.append(("visible fields", "includes " + ", ".join(wanted), "lacks " + ", ".join(missing)))
    return out


def best_view(spec: dict, nodes: list, names: dict, visible: list) -> "tuple | None":
    """(index, node, differences) of the view with the name of `spec` that departs least (ties: the first).

    A view that selects other cards, or lays them out another way, departs more than any that only looks different."""
    def weight(gaps):
        return (not {a for a, _, _ in gaps} <= BY_HAND, len(gaps))

    best = None
    for index, node in enumerate(nodes):
        if (node.get("name") or "").casefold() == spec["name"].casefold():
            gaps = view_differences(spec, node, names, visible)
            if best is None or weight(gaps) < weight(best[2]):
                best = (index, node, gaps)
    return best


def audit(standard: dict, names: dict, board: dict) -> list:
    """Deviations as (level, what, expected, found, causes, key): broken first, then different.

    The key says what the deviation is, for the code that corrects it: ("field", key, "missing" | "type" |
    "options"), ("column", key or name, "missing" | "extra" | "order"), ("view", name, "missing") or
    ("view", name, "differs", index, aspects), ("automation", name), ("description",), ("readme",)."""
    broken, different = [], []
    fields = {n["name"].casefold(): n for n in nodes_of(board.get("fields")) if n.get("name")}

    status_ok = False
    for spec in standard["fields"]:
        name = names[spec["key"]]
        node = fields.get(name.casefold())
        expected = f'a {spec["type"]} field named {name}'
        if not node:
            broken.append(("broken", f"field {name} missing", expected, "no such field", spec["causes"],
                           ("field", spec["key"], "missing")))
            continue
        if node.get("dataType") != spec["type"]:
            broken.append(("broken", f"field {name} has another type", expected,
                           f'a {node.get("dataType")} field', spec["causes"], ("field", spec["key"], "type")))
            continue
        found = [o["name"] for o in node.get("options") or []]
        if spec["key"] == "status":
            status_ok = True
            columns = found
        elif "options" in spec and [o.casefold() for o in found] != [o.casefold() for o in spec["options"]]:
            different.append(("different", f"field {name} has other options", ", ".join(spec["options"]),
                              ", ".join(found) or "none", spec["options_causes"], ("field", spec["key"], "options")))

    if status_ok:
        have = {c.casefold() for c in columns}
        wanted = standard["columns"]
        for column in wanted:
            if names[column["key"]].casefold() not in have:
                broken.append(("broken", f'column {names[column["key"]]} missing',
                               f'a {names["status"]} option named {names[column["key"]]}',
                               "options: " + ", ".join(columns), column["causes"],
                               ("column", column["key"], "missing")))
        expected_names = {names[c["key"]].casefold() for c in wanted}
        for extra in (c for c in columns if c.casefold() not in expected_names):
            different.append(("different", f"extra column {extra}", "only the standard columns",
                              f"a column named {extra}", standard["column_rules"]["extra"], ("column", extra, "extra")))
        order = [names[c["key"]] for c in wanted if names[c["key"]].casefold() in have]
        seen = [c for c in columns if c.casefold() in expected_names]
        if [c.casefold() for c in seen] != [c.casefold() for c in order]:
            different.append(("different", "columns out of order", ", ".join(order), ", ".join(seen),
                              standard["column_rules"]["order"], ("column", "order", "order")))

    nodes = nodes_of(board.get("views"))
    for spec in standard["views"]:
        found = best_view(spec, nodes, names, standard["visible"])
        if not found:
            different.append(("different", f'view {spec["name"]} missing', f'a view named {spec["name"]}',
                              "no such view", spec["causes"], ("view", spec["name"], "missing")))
            continue
        index, _, gaps = found
        if gaps:
            causes = [spec["filter_causes"] if a == "filter" else standard["view_rules"][a] for a, _, _ in gaps]
            lag = any(a in ("sort", "grouping", "columns by") for a, _, _ in gaps)
            different.append(("different", f'view {spec["name"]} differs in ' + ", ".join(a for a, _, _ in gaps),
                              "; ".join(f"{a}: {e}" for a, e, _ in gaps),
                              "; ".join(f"{a}: {f}" for a, _, f in gaps),
                              "; ".join(dict.fromkeys(causes)) + (f" ({LAG})" if lag else ""),
                              ("view", spec["name"], "differs", index, tuple(a for a, _, _ in gaps))))

    enabled = {n["name"].casefold(): n.get("enabled") for n in nodes_of(board.get("workflows")) if n.get("name")}
    for spec in standard["automations"]:
        state = enabled.get(spec["name"].casefold())
        if state is not True:
            broken.append(("broken", f'automation {spec["name"]} ' + ("is off" if state is False else "is absent"),
                           "enabled", "off" if state is False else "absent", spec["causes"],
                           ("automation", spec["name"])))

    for key, label, section in (("shortDescription", "description", "description"), ("readme", "README", "readme")):
        if not (board.get(key) or "").strip():
            different.append(("different", f"the board has no {label}", f"a {label} that is not empty",
                              "empty", standard[section]["causes"], (section,)))
    return broken + different


# ── cards: a warning beside the deviations ─────────────────────────────────

def days_in_column(value: dict, now: datetime) -> "timedelta | None":
    """Time since the Status value changed; None when its date is missing or unreadable."""
    try:
        return max(now - datetime.fromisoformat(value["updatedAt"].replace("Z", "+00:00")), timedelta())
    except (KeyError, AttributeError, TypeError, ValueError):
        return None


def card_name(content: "dict | None") -> str:
    if not content:
        return "a card this account cannot see"
    found = re.search(r"([\w.-]+/[\w.-]+)/(?:issues|pull)/(\d+)", content.get("url") or "")
    return (f"{found[1]}#{found[2]}" if found else "draft") + f' "{content.get("title")}"'


def read_work(run, standard: dict, names: dict, board: dict, now: datetime) -> tuple:
    """(the line with the two counts, the lines of both lists); BoardError when the cards cannot be trusted."""
    field = next((n for n in nodes_of(board.get("fields"))
                  if (n.get("name") or "").casefold() == names["status"].casefold()), {})
    options = [o["name"] for o in field.get("options") or []]
    for key in ("in_progress", "review", "done"):
        if names[key].casefold() not in {o.casefold() for o in options}:
            raise BoardError(f"the board has no column named {names[key]}")
    # GitHub answers zero cards, and no error, to a filter it does not understand: `known` tells zero from that
    qualifier = re.sub(r"\s+", "-", names["status"].strip()).casefold()

    def inside(*columns):
        return f"{qualifier}:" + ",".join(quote(c) for c in columns)

    data = run(WORK_QUERY, {"project": board["id"], "field": names["status"], "known": inside(*options),
                            "open": inside(names["in_progress"], names["review"]) + " is:open",
                            "closed": f'is:issue is:closed -{inside(names["done"])}'})
    node = (data or {}).get("node") or {}
    total = {}
    for key in ("all", "known", "stalled", "closed_outside_done"):
        total[key] = (node.get(key) or {}).get("totalCount")
        if not isinstance(total[key], int):
            raise BoardError("the answer lacks part of the cards")
    if total["all"] and not total["known"]:
        raise BoardError(f"GitHub found no card with the filter {qualifier}:, so a zero would prove nothing")

    limit, rows, read = standard["stalled_after_days"], {}, {}
    for key in ("stalled", "closed_outside_done"):
        items = node[key].get("nodes")
        if not isinstance(items, list) or None in items or not items and total[key]:
            raise BoardError("the answer lacks part of the cards")
        read[key], rows[key] = len(items), []
        for item in items:
            value = item.get("fieldValueByName") or {}
            spent = days_in_column(value, now)
            if key == "stalled" and spent is not None and spent <= timedelta(days=limit):
                continue
            since = "time unknown" if spent is None else f"{spent.days} day" + "s" * (spent.days != 1)
            rows[key].append((spent is None, -(spent or timedelta()),
                              f'  - {card_name(item.get("content"))}, {value.get("name") or "no column"}, {since}'))

    partial = total["stalled"] > read["stalled"]
    count = ("at least " if partial else "") + f'{len(rows["stalled"])} stalled'
    details = []
    for key, title in (("stalled", f'stalled (open, in {names["in_progress"]} or {names["review"]} '
                                   f"for more than {limit} days):"),
                       ("closed_outside_done", f'closed outside {names["done"]}:')):
        more = total[key] > read[key]
        if rows[key] or more:
            details += [title] + [line for *_, line in sorted(rows[key])]
        if more:
            details.append(f"  only {read[key]} of {total[key]} cards were read; this list is not complete")
    return f'cards: {count}, {total["closed_outside_done"]} closed outside {names["done"]}', details


def work_lines(run, standard: dict, names: dict, board: dict, now: datetime) -> tuple:
    """read_work(), or the line that says the cards were not checked: it never stops the report."""
    try:
        return read_work(run, standard, names, board, now)
    except (BoardError, Refused, mover().BoardError) as error:
        return f"cards: not checked: {error}", []


def eye_lines(standard: dict, names: dict, prefix: str = "") -> list:
    """The "check by eye" items as lines: what, then where to click."""
    out = []
    for item in standard["eye"]:
        out += ["  - " + prefix + item["what"].format_map(names), "      where: " + item["where"].format_map(names)]
    return out


def report(board: dict, where: str, deviations: list, standard: dict, names: dict, say, work: tuple) -> int:
    head = f'{where} "{board.get("title")}" ({board.get("url")}): '
    broken = sum(d[0] == "broken" for d in deviations)
    say(head + (f"out of the standard: {broken} broken, {len(deviations) - broken} different" if deviations
                else "in the standard"))
    counts, details = work
    say(counts)  # the second line: the backlog skill reads only the first two
    for level, what, expected, found, causes, _ in deviations:
        say(f"{level}: {what}\n    expected: {expected}\n    found: {found}\n    causes: {causes}")
    for line in details:
        say(line)
    say("check by eye (the API cannot show these):")
    for line in eye_lines(standard, names):
        say(line)
    return OUT if deviations else IN_STANDARD


# ── plan: from deviations to changes ──────────────────────────────────────

KIND_OF = {"SINGLE_SELECT": "IssueFieldSingleSelect", "NUMBER": "IssueFieldNumber"}


def fetch_board(read, owner: str, number: int, where: str) -> tuple:
    """(board, owner type) from the query answer; BoardError when it cannot be read."""
    try:
        data = read(QUERY, {"owner": str(owner), "number": int(number)})
    except (BoardError, Refused, mover().BoardError) as error:
        raise BoardError(f"board {where} could not be read: {error}") from None
    if not (data or {}).get("repositoryOwner"):
        raise BoardError(f"owner {owner} not found or not visible")
    board = data["repositoryOwner"].get("projectV2")
    if not board:
        raise BoardError(f"board {where} not found or not visible to this token")
    return board, data["repositoryOwner"].get("__typename")


def untouched(node: dict, github: dict, own: "dict | None" = None) -> bool:
    """True when the view still has, whole, the configuration `github` describes; `own`: field name -> this board's."""
    own = own or {}

    def low(items):
        return [own.get(str(x), str(x)).casefold() for x in items]

    def sorting(text):
        field, _, direction = text.rpartition(" ")
        return f"{own.get(field, field)} {direction}"

    sort = [f'{(n.get("field") or {}).get("name")} {n.get("direction")}' for n in nodes_of(node.get("sortByFields"))]
    return (node.get("name") == github["name"] and node.get("layout") == github["layout"]
            and (node.get("filter") or "").strip() == github["filter"].strip()
            and low(names_in(node.get("fields"))) == low(github["visible"])
            and low(sort) == low(sorting(x) for x in github["sort"])
            and low(names_in(node.get("groupByFields"))) == low(github["group"])
            and low(names_in(node.get("verticalGroupByFields"))) == low(github["columns"]))


def desired(spec: dict, standard: dict, names: dict) -> dict:
    """What a standard view is, with the names of this board."""
    def name(ref):
        return names.get(ref, ref)

    return {"name": spec["name"], "layout": spec["layout"],
            "filter": spec["filter"].format_map({k: quote(v) for k, v in names.items()}),
            "visible": [name(f) for f in standard["visible"] + spec.get("visible_extra", [])],
            "extra": [name(f) for f in spec.get("visible_extra", [])],
            "sort": [[name(s["field"]), s["direction"]] for s in spec.get("sort", []) if not s.get("by_hand")],
            "group": [name(g) for g in spec.get("group", [])],
            "columns": [name(c) for c in spec.get("columns", [])]}


def org_fields(read, owner: str, notes: list) -> list:
    """The issue fields of the organization; none, and a note, when GitHub refuses; BoardError when no answer."""
    try:
        data = read(ORG_QUERY, {"owner": str(owner)})
        return ((((data or {}).get("organization") or {}).get("issueFields") or {}).get("nodes")) or []
    except Refused as error:
        notes.append(f"the organization's fields could not be read ({error}); a new field is created instead")
        return []


def make_plan(standard: dict, names: dict, board: dict, kind: "str | None", owner: str, read) -> dict:
    """The changes the API can make, what is left for the screen and the views kept; from the deviations only."""
    devs = audit(standard, names, board)
    nodes = nodes_of(board.get("views"))
    url = board.get("url")
    by_key = {s["key"]: s for s in standard["fields"]}
    plan = {"deviations": devs, "changes": [], "screen": [], "kept": [], "notes": []}

    def where_of(screen_kind, what, number=""):
        return standard["screen"][screen_kind].format_map({**names, "url": url, "number": number, "what": what})

    own = {s["name"]: names[s["key"]] for s in standard["fields"]}
    missing, view_devs = [], {}
    for level, text, _, _, _, key in devs:
        if key[0] == "field" and key[2] == "missing" and key[1] != "status":
            missing.append(by_key[key[1]])
        elif key[0] == "field":
            plan["screen"].append({"text": text, "where": where_of("field", names[key[1]])})
        elif key[0] == "column":
            plan["screen"].append({"text": text, "where": where_of("column", text)})
        elif key[0] == "automation":
            plan["screen"].append({"text": text, "where": where_of("automation", key[1])})
        elif key[0] == "view":
            view_devs[key[1]] = key
    if missing:
        have = org_fields(read, owner, plan["notes"]) if kind == "Organization" else []
        for spec in missing:
            match = next((n for n in have if (n.get("name") or "").casefold() == names[spec["key"]].casefold()
                          and n.get("__typename") == KIND_OF.get(spec["type"]) and n.get("id")), None)
            change = {"op": "field", "name": names[spec["key"]], "type": spec["type"]}
            if match:
                change["link"] = match["id"]
            elif spec["type"] == "SINGLE_SELECT":
                change["options"] = spec.get("options_at_birth") or spec.get("options") or []
            plan["changes"].append(change)

    judged = {(best_view(s, nodes, names, standard["visible"]) or (None,))[0] for s in standard["views"]} - {None}
    taken, adjusts, creates, beside = set(), [], [], set()

    def adjust(index, spec):
        taken.add(index)
        node = nodes[index]
        adjusts.append({"op": "view", "id": node.get("id"), "number": node.get("number"),
                        "from": {"name": node.get("name"), "layout": node.get("layout"),
                                 "filter": node.get("filter") or "", "visible": names_in(node.get("fields"))},
                        "to": desired(spec, standard, names)})

    def free(test):
        return next((i for i, n in enumerate(nodes) if i not in taken and test(i, n)), None)

    for spec in standard["views"]:
        key = view_devs.get(spec["name"])
        if not key:
            continue
        same = [i for i, n in enumerate(nodes) if (n.get("name") or "").casefold() == spec["name"].casefold()]
        before = [p for p in standard["previous_views"] if p["name"] == spec["name"]]
        old = next((i for i in same if any(not view_differences(p, nodes[i], names, standard["visible"])
                                           for p in before)), None)
        if old is not None and not set(key[4]) <= BY_HAND:
            # only the filter is sent: the order cannot be written back, and Type is not even in the answer
            node = nodes[old]
            taken.add(old)
            adjusts.append({"op": "view", "filter_only": True, "id": node.get("id"), "number": node.get("number"),
                            "from": {"name": node.get("name"), "layout": node.get("layout"),
                                     "filter": node.get("filter") or "", "visible": names_in(node.get("fields"))},
                            "to": desired(spec, standard, names)})
            left = [a for a, _, _ in view_differences(spec, node, names, standard["visible"]) if a in BY_HAND]
            if left:
                plan["screen"].append({"text": f'view {spec["name"]} differs in ' + ", ".join(left),
                                       "where": where_of("view", spec["name"], node.get("number"))})
            if old != key[3]:
                beside.add(key[3])
            continue
        # a second view with the name is the most this makes: whatever GitHub answers, a new run adds no third one
        if key[2] == "differs" and (set(key[4]) <= BY_HAND or len(same) > 1 and not any(
                untouched(nodes[i], g, own) for i in same for g in standard["github_views"])):
            number = nodes[key[3]].get("number")
            plan["screen"].append({"text": f'view {spec["name"]} differs in ' + ", ".join(key[4]),
                                   "where": where_of("view", spec["name"], number)})
            continue
        if key[2] == "differs":
            target = next((i for i in sorted(same, key=lambda i: i != key[3]) if i not in taken
                           and any(untouched(nodes[i], g, own) for g in standard["github_views"])), None)
        else:
            # the name alone proves nothing: only a view exactly as this script leaves it halfway is finished
            to = desired(spec, standard, names)
            half = {"name": spec["name"] + UNFINISHED, "layout": to["layout"],
                    "visible": [f for f in to["visible"] if f not in to["extra"]],
                    "sort": [" ".join(x) for x in to["sort"]], "group": to["group"], "columns": to["columns"]}
            filters = [to["filter"], *(desired(p, standard, names)["filter"] for p in before)]
            target = free(lambda i, n: any(untouched(n, {**half, "filter": f}) for f in filters))
            for gh in standard["github_views"]:
                if target is not None:
                    break
                if gh["becomes"] == spec["name"]:
                    target = free(lambda i, n, gh=gh: i not in judged and untouched(n, gh, own))
        if target is not None:
            adjust(target, spec)
            if key[2] == "differs" and target != key[3]:
                beside.add(key[3])
        else:
            to = desired(spec, standard, names)
            creates.append({"op": "view", "create": True, "to": to})
            if key[2] == "differs":
                beside.add(key[3])
    plan["changes"] += adjusts + creates
    for change in adjusts + creates:  # an order GitHub refuses (Closed) is never written: it is a click afterwards
        spec = next(s for s in standard["views"] if s["name"] == change["to"]["name"])
        hand = [f'{names.get(s["field"], s["field"])} {s["direction"]}' for s in spec.get("sort", []) if s.get("by_hand")]
        if hand and not change.get("filter_only"):
            plan["notes"].append(f'view {spec["name"]}: its order ({", ".join(hand)}) and its grouping are not written, '
                                 "because GitHub refuses them; they are set on the screen afterwards")

    for index, node in enumerate(nodes):
        if index in taken or (index in judged and index not in beside):
            continue
        number = node.get("number")
        text = f'view "{node.get("name")}": kept, outside the standard; it can be deleted by hand'
        if index in beside:
            text = (f'view "{node.get("name")}" keeps its name; a standard view with that name is made beside it, '
                    "and this one is outside the standard; it can be deleted by hand")
        plan["kept"].append({"text": text, "where": where_of("delete view", node.get("name"), number)})

    for key, section, label in (("shortDescription", "description", "description"), ("readme", "readme", "README")):
        if (board.get(key) or "").strip():
            continue
        if section == "description":
            text = standard["description"]["text"].format_map(names)
        else:
            try:
                text = HERE.with_name(standard["readme"]["file"]).read_text(encoding="utf-8").format_map(names)
            except (OSError, KeyError, ValueError) as error:
                raise BoardError(f"the README text cannot be read: {error}") from None
        plan["changes"].append({"op": section, "text": text})
    return plan


def code_of(where: str, board: dict, changes: list) -> str:
    return hashlib.sha256(json.dumps([where, board, changes], sort_keys=True).encode()).hexdigest()[:8]


def layout_word(layout) -> str:
    return LAYOUT_REST.get(layout, str(layout))


def describe(change: dict) -> str:
    """One change as the reader sees it in the list."""
    op = change["op"]
    if op == "field":
        how = ("link the organization's field of the same name" if change.get("link")
               else "with the options " + ", ".join(change["options"]) if change.get("options") else "a number field")
        return f'add the field {change["name"]} ({change["type"]}): {how}'
    if op == "view":
        to = change["to"]
        body = (f'{layout_word(to["layout"])}, filter: {to["filter"] or "none"}, fields: {", ".join(to["visible"])}'
                + "".join(f"; {label}: {', '.join(' '.join(x) if isinstance(x, list) else x for x in to[key])}"
                          for key, label in (("sort", "sorted by"), ("group", "grouped by"), ("columns", "columns by"))
                          if to[key]))
        if change.get("create"):
            late = (f'; it is created as "{to["name"]} (unfinished)" and finished right after, because GitHub does not '
                    f'accept {", ".join(to["extra"])} when a view is created') if to["extra"] else ""
            return f'create the view "{to["name"]}" ({body}){late}'
        old = change["from"]
        if change.get("filter_only"):
            return (f'change only the filter of the view "{old["name"]}", from {old["filter"]} to {to["filter"]}; '
                    "its layout, fields and order are not written")
        return (f'change the view "{old["name"]}" ({layout_word(old["layout"])}, filter: {old["filter"] or "none"}, '
                f'fields: {", ".join(old["visible"])}) into "{to["name"]}" ({body})')
    label = "description" if op == "description" else "README"
    text = change["text"]
    if op == "readme":
        text = "\n" + "\n".join("        " + x for x in text.splitlines())
    return f'write the {label}, empty now: {text}'


def change_key(change: dict) -> tuple:
    """What a change is about, the same before and after one of its two steps is done."""
    return ("view", change["to"]["name"]) if change["op"] == "view" else (change["op"], change.get("name"))


def show_list(board: dict, where: str, plan: dict, standard: dict, names: dict, say) -> None:
    devs = plan["deviations"]
    head = f'{where} "{board.get("title")}" ({board.get("url")}): '
    broken = sum(d[0] == "broken" for d in devs)
    say(head + ("in the standard" if not devs else
                f'out of the standard: {broken} broken, {len(devs) - broken} different; '
                f'{len(plan["changes"])} the API can correct'))
    for note in plan["notes"]:
        say("note: " + note)
    if plan["changes"]:
        say("changes:")
        for number, change in enumerate(plan["changes"], 1):
            say(f"  {number}. {describe(change)}")
    elif devs:
        say("nothing the API can correct")
    say("on the screen (by hand):")
    for item in plan["screen"]:
        say(f'  - {item["text"]}\n      where: {item["where"]}')
    for line in eye_lines(standard, names, "check: "):
        say(line)
    if plan["kept"]:
        say("views kept, outside the standard:")
        for item in plan["kept"]:
            say(f'  - {item["text"]}\n      where: {item["where"]}')


# ── apply ─────────────────────────────────────────────────────────────────

def field_ref(board: dict, name: str) -> dict:
    node = next((n for n in nodes_of(board.get("fields")) if (n.get("name") or "").casefold() == name.casefold()), None)
    if not node or not node.get("id") or not node.get("databaseId"):
        raise Refused(f"the board has no field {name}")
    return node


def graphql_write(post, key: str, payload: dict) -> dict:
    return post("graphql", {"query": MUTATIONS[key], "variables": {"input": payload}})


def shown(data: dict, root: str, leaf: str) -> dict:
    node = ((data or {}).get(root) or {}).get(leaf)
    if not isinstance(node, dict):
        raise Refused("GitHub accepted the change and shows something else")
    return node


def finish_view(post, board: dict, view_id: str, to: dict) -> None:
    """updateProjectV2View with the final name, layout, filter and visible fields; read back from the answer."""
    ids = [field_ref(board, n)["id"] for n in to["visible"]]
    data = graphql_write(post, "view", {"viewId": view_id, "name": to["name"], "layout": to["layout"],
                                        "filter": to["filter"], "configuration": {"visibleFieldIds": ids}})
    node = shown(data, "updateProjectV2View", "projectV2View")
    got = {(n or {}).get("name", "").casefold() for n in (node.get("fields") or {}).get("nodes") or []}
    if (node.get("name") != to["name"] or node.get("layout") != to["layout"]
            or normal(node.get("filter")) != normal(to["filter"]) or not {n.casefold() for n in to["visible"]} <= got):
        raise Refused("GitHub accepted the change and shows something else")


def apply_change(post, change: dict, board: dict, kind: "str | None", owner: str, number: int) -> str:
    """Make one change; the text for `done:`. Refused or BoardError from GitHub pass through."""
    op = change["op"]
    if op == "field":
        if change.get("link"):
            data = graphql_write(post, "link", {"projectId": board["id"], "issueFieldId": change["link"]})
            root = "createProjectV2IssueField"
        else:
            payload = {"projectId": board["id"], "dataType": change["type"], "name": change["name"]}
            if change["type"] == "SINGLE_SELECT":
                payload["singleSelectOptions"] = [{"name": o, "color": "GRAY", "description": ""}
                                                  for o in change["options"]]
            data, root = graphql_write(post, "create", payload), "createProjectV2Field"
        node = shown(data, root, "projectV2Field")
        if (node.get("name") or "").casefold() != change["name"].casefold() or node.get("dataType") != change["type"]:
            raise Refused("GitHub accepted the change and shows something else")
        return f'the field {change["name"]} is on the board'
    if op in ("description", "readme"):
        key = "shortDescription" if op == "description" else "readme"
        if (board.get(key) or "").strip():
            raise Refused("it has text now, and text is never written over")
        data = graphql_write(post, "text", {"projectId": board["id"], key: change["text"]})
        if (shown(data, "updateProjectV2", "projectV2").get(key) or "").strip() != change["text"].strip():
            raise Refused("GitHub accepted the change and shows something else")
        return f"the {'description' if op == 'description' else 'README'} is written"
    to = change["to"]
    if change.get("filter_only"):
        old = change["from"]
        node = shown(graphql_write(post, "view", {"viewId": change["id"], "filter": to["filter"]}),
                     "updateProjectV2View", "projectV2View")
        if (node.get("name"), node.get("layout"), normal(node.get("filter"))) != (
                old["name"], old["layout"], normal(to["filter"])) or names_in(node.get("fields")) != old["visible"]:
            raise Refused("GitHub accepted the change and shows something else")
        return f'the filter of the view "{old["name"]}" is corrected'
    if not change.get("create"):
        finish_view(post, board, change["id"], to)
        old = change["from"]["name"]
        return f'the view "{old}" is ' + ("adjusted" if old == to["name"] else f'now "{to["name"]}"')
    first = [n for n in to["visible"] if n not in to["extra"]]
    ids = {n: field_ref(board, n) for n in to["visible"]}
    for name, _ in to["sort"]:
        ids.setdefault(name, field_ref(board, name))
    for name in to["group"] + to["columns"]:
        ids.setdefault(name, field_ref(board, name))
    body = {"name": to["name"] + (UNFINISHED if to["extra"] else ""), "layout": LAYOUT_REST[to["layout"]],
            "filter": to["filter"], "visible_fields": [ids[n]["databaseId"] for n in first]}
    if to["sort"]:
        body["sort_by"] = [[ids[n]["databaseId"], d.lower()] for n, d in to["sort"]]
    if to["group"]:
        body["group_by"] = [ids[n]["databaseId"] for n in to["group"]]
    if to["columns"] and to["layout"] == "BOARD_LAYOUT":
        body["vertical_group_by"] = [ids[n]["databaseId"] for n in to["columns"]]
    body = {k: v for k, v in body.items() if v not in ("", [])}
    done = post(f'{"orgs" if kind == "Organization" else "users"}/{owner}/projectsV2/{number}/views', body)
    if not to["extra"]:
        return f'the view "{to["name"]}" is created'
    if not done.get("node_id"):
        raise Refused(f'the view was created as "{body["name"]}" and GitHub did not say which one it is; '
                      "it is finished the next time this runs")
    try:
        finish_view(post, board, done["node_id"], to)
    except Refused as error:
        raise Refused(f'{error}; the view stays as "{body["name"]}" and is finished the next time this runs') from None
    return f'the view "{to["name"]}" is created'


def read_cards(read, project_id: str) -> dict:
    """item id -> {"title": ..., "values": {field name: value}}; BoardError when anything is cut short."""
    keys = ("text", "number", "date", "option", "iteration", "multi",
            "issueDate", "issueOption", "issueNumber", "issueText", "issueMulti")
    cards, after, cursors, total = {}, None, set(), 0
    while True:
        try:
            data = read(CARDS_QUERY, {"project": project_id, "after": after})
        except Refused as error:
            raise BoardError(str(error)) from None
        items = ((data or {}).get("node") or {}).get("items")
        if not isinstance(items, dict) or not isinstance(items.get("nodes"), list):
            raise BoardError("the cards could not be read")
        total = items.get("totalCount") or 0
        for item in items["nodes"]:
            values = (item or {}).get("fieldValues") or {}
            if not (item or {}).get("id") or not isinstance(values.get("nodes"), list) \
                    or (values.get("totalCount") or 0) > len(values["nodes"]):
                raise BoardError("a card has more values than could be read")
            content = item.get("content") or {}
            got = {}
            for node in values["nodes"]:
                node = node or {}
                name = (node.get("field") or {}).get("name")
                inner = node.get("issueFieldValue") if "issueFieldValue" in node else node
                for key in keys:
                    if name and isinstance(inner, dict) and key in inner:
                        got[name] = inner[key]
                        break
            cards[item["id"]] = {"title": content.get("url") or content.get("title") or "", "values": got}
        info = items.get("pageInfo") or {}
        if not info.get("hasNextPage"):
            break
        after = info.get("endCursor")
        if not after or after in cursors:
            raise BoardError("the cards could not be paged")
        cursors.add(after)
    if total > len(cards):
        raise BoardError("some cards could not be read")
    return cards


def save_copy(state_dir: Path, owner: str, number: int, board: dict, cards: dict) -> Path:
    """The copy, created exclusively: directory 0700, file 0600. OSError when it cannot be saved."""
    folder = state_dir / "ai-skills" / "boards"
    os.makedirs(folder, mode=0o700, exist_ok=True)
    path = folder / f'{owner}-{number}-{datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")}.json'
    with os.fdopen(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600), "w", encoding="utf-8") as handle:
        json.dump({"board": board, "cards": cards}, handle, indent=2, sort_keys=True)
    return path


def card_differences(before: dict, after: dict) -> list:
    out = []
    for item, card in before.items():
        if item not in after:
            out.append(f'the card {card["title"] or item} is gone')
            continue
        for name, value in card["values"].items():
            now = after[item]["values"].get(name)
            if now != value:
                is_now = f"is {now!r}" if name in after[item]["values"] else "is gone"
                out.append(f'the card {card["title"] or item}: {name} was {value!r} and {is_now}')
    return out


def run_apply(owner, number, names: dict, standard: dict, approve: "str | None", post, sleep, state_dir: Path,
              say, board_arg: "str | None") -> int:
    where = f"{owner}/{number}"

    def read(query, variables):
        return post("graphql", {"query": query, "variables": variables})

    def load():
        board, kind = fetch_board(read, owner, number, where)
        return board, kind, make_plan(standard, names, board, kind, owner, read)

    try:
        board, kind, plan = load()
        code = code_of(where, board, plan["changes"])
        if plan["changes"] and approve is not None and approve.strip().lower() != code:
            say("the board or the list changed since the code was shown; nothing was written")
            approve = None
        show_list(board, where, plan, standard, names, say)
        if not plan["changes"]:
            return IN_STANDARD
        if board.get("viewerCanUpdate") is not True:
            say("not applied: this token cannot change the board")
            return NOT_CHECKED
        if approve is None:
            command = f'python3 {HERE}' + (f" --board {board_arg}" if board_arg else "")
            say(f"nothing was changed. To apply: {command} --apply --approve {code}")
            return OUT
        before = read_cards(read, board["id"])
        # reading the cards of a large board takes a while: look again right before the first write
        if fetch_board(read, owner, number, where)[0] != board:
            say("the board changed while its cards were read; nothing was written. Run --apply again for a new list")
            return OUT
    except BoardError as error:
        say(f"not checked: {error}; nothing was written")
        return NOT_CHECKED
    try:
        path = save_copy(state_dir, owner, number, board, before)
    except OSError as error:
        say(f"nothing was changed: the copy could not be saved: {error}")
        return NOT_CHECKED
    say(f"copy of the board and of {len(before)} cards saved in {path}")

    changes, done, refused, stopped, fresh = plan["changes"], [], [], None, False
    for index, change in enumerate(changes):
        if change["op"] != "field" and any(c["op"] == "field" for c in done) and not fresh:
            try:
                board, kind = fetch_board(read, owner, number, where)
                fresh = True
            except BoardError as error:
                stopped = (index, None, str(error))
                break
        try:
            text = apply_change(post, change, board, kind, owner, number)
            done.append(change)
            say("done: " + text)
        except Refused as error:
            refused.append((change, str(error)))
        except BoardError as error:
            stopped = (index, change, str(error))
            break
    if stopped:
        index, change, reason = stopped
        say(f"stopped: GitHub did not answer ({reason}). Done: {len(done)}.")
        if change:
            say(f"not known if it was done: {describe(change)}")
        for rest in changes[index + (1 if change else 0):]:
            say(f"not done: {describe(rest)}")
        for item, why in refused:
            say(f"GitHub refused: {describe(item)}\n    reason: {why}")
        say("the cards were not compared; run this again, the list is rebuilt from the board")
        return PARTIAL

    def compared() -> "int | None":
        """Compare the cards and say it; None when they could not be read."""
        try:
            differences = card_differences(before, read_cards(read, board["id"]))
        except BoardError as error:
            say(f"applied, but the cards could not be compared ({error})")
            return None
        if differences:
            say(f"{len(differences)} difference(s) in the cards (someone else may have changed them meanwhile):")
            for line in differences[:20]:
                say("  - " + line)
        say(f"cards compared: {len(before)}" + ("" if differences else ", nothing changed in them") + f"; copy: {path}")
        return len(differences)

    differences = compared()
    skip, left = {change_key(c) for c, _ in refused}, []
    for attempt in range(3):
        try:
            _, _, final = load()
        except (BoardError, Refused):
            say("applied, but the result could not be read back; check the board and run this again")
            return PARTIAL
        left = [c for c in final["changes"] if change_key(c) not in skip]
        if not left:
            break
        if attempt < 2:
            sleep(2)
    if left:
        say("GitHub does not show it yet: " + "; ".join(describe(c) for c in left) + ". Run this again in a while.")
        return PARTIAL
    say(f"applied: {len(done)} change(s); refused: {len(refused)}")
    if refused or final["screen"] or final["kept"]:
        say("on the screen (by hand):")
        for change, reason in refused:
            say(f"  - GitHub refused: {describe(change)}\n      reason: {reason}")
        for item in final["screen"]:
            say(f'  - {item["text"]}\n      where: {item["where"]}')
        for line in eye_lines(standard, names, "check: "):
            say(line)
        for item in final["kept"]:
            say(f'  - {item["text"]}\n      where: {item["where"]}')
    devs = final["deviations"]
    broken = sum(d[0] == "broken" for d in devs)
    say(f"{where}: " + (f"still out of the standard: {broken} broken, {len(devs) - broken} different; "
                        "the items above are done by hand" if devs else "in the standard, apart from what has to be checked by eye"))
    return PARTIAL if refused or differences or differences is None else IN_STANDARD


# ── run ───────────────────────────────────────────────────────────────────

def run_check(board_arg: "str | None", start: Path, run=None, say=print, apply: bool = False,
              approve: "str | None" = None, post=None, sleep=time.sleep, state_dir: "Path | None" = None,
              now: "datetime | None" = None) -> int:
    if approve is not None and not apply:
        say("usage: --approve only goes with --apply")
        return USAGE
    given = None
    if board_arg is not None:
        given = re.fullmatch(r"([\w.-]+)/(\d+)", board_arg)
        if not given:
            say(f"usage: --board takes OWNER/NUMBER, not '{board_arg}'")
            return USAGE
    try:
        standard = load_standard()
        try:
            config, config_error = mover().load_config(start), None
        except mover().BoardError as error:
            config, config_error = None, str(error)
        if given:
            owner, number = given[1], int(given[2])
            project = mover().section(config or {}, "project")
            if str(project.get("owner")).casefold() != owner.casefold() or project.get("number") != number:
                config = None
        else:
            if config is None:
                raise BoardError(config_error)
            if str(config.get("board_standard")).strip().casefold() in ("off", "false", "no"):
                say("the board standard check is turned off in the configuration (board_standard: off)")
                return NOT_CHECKED
            owner, number = config["project"]["owner"], config["project"]["number"]
        names = names_of(standard, config)
        where = f"{owner}/{number}"
        if apply:
            state = state_dir or Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state")
            return run_apply(owner, number, names, standard, approve, post or real_post, sleep, state, say, board_arg)
        board, _ = fetch_board(run or mover().graphql, owner, number, where)
        deviations = audit(standard, names, board)
    except BoardError as error:
        say(f"not checked: {error}")
        return NOT_CHECKED
    work = work_lines(run or mover().graphql, standard, names, board, now or datetime.now(timezone.utc))
    return report(board, where, deviations, standard, names, say, work)


# ── selftest ──────────────────────────────────────────────────────────────

def build(standard: dict, names: dict) -> dict:
    """A board in exactly the standard, shaped as the API answers, with extras the standard does not ask for."""
    def conn(nodes):
        return {"totalCount": len(nodes), "nodes": nodes}

    def field(spec):
        node = {"name": names[spec["key"]], "dataType": spec["type"]}
        if spec["key"] == "status":
            node["options"] = [{"name": names[c["key"]]} for c in standard["columns"]]
        elif "options" in spec:
            node["options"] = [{"name": o} for o in spec["options"]]
        elif spec["type"] == "SINGLE_SELECT":
            node["options"] = []
        return node

    def view(spec):
        def name(ref):
            return names.get(ref, ref)

        visible = [name(f) for f in standard["visible"] + spec.get("visible_extra", [])] + ["Labels"]
        return {"name": spec["name"], "layout": spec["layout"],
                "filter": spec["filter"].format_map({k: quote(v) for k, v in names.items()}),
                "fields": conn([{"name": f} for f in visible]),
                "sortByFields": conn([{"direction": s["direction"], "field": {"name": name(s["field"])}}
                                      for s in spec.get("sort", [])]),
                "groupByFields": conn([{"name": name(g)} for g in spec.get("group", [])]),
                "verticalGroupByFields": conn([{"name": name(c)} for c in spec.get("columns", [])])}

    return finish({"url": "https://github.com/orgs/acme/projects/1", "title": "ACME", "shortDescription": "A board.",
                   "readme": "# Read me",
                   "fields": conn([field(s) for s in standard["fields"]] + [{"name": "Labels", "dataType": "LABELS"}]),
                   "views": conn([view(s) for s in standard["views"]]
                                 + [{**view(standard["views"][0]), "name": "Mine"}]),
                   "workflows": conn([{"name": a["name"], "enabled": True} for a in standard["automations"]]
                                     + [{"name": "Extra flow", "enabled": False}])})


BUILTIN = ("Title", "Assignees", "Linked pull requests", "Parent issue", "Sub-issues progress", "Closed",
           "Start date", "Target date", "Repository")


def finish(board: dict) -> dict:
    """Give a built board the ids, numbers and built-in fields GitHub gives; safe to call twice."""
    board.setdefault("id", "PVT_1")
    board.setdefault("viewerCanUpdate", True)
    fields = board["fields"]["nodes"]
    fields += [{"name": n, "dataType": "TEXT"} for n in BUILTIN if n not in {f["name"] for f in fields}]
    for index, node in enumerate(fields, 1):
        node.setdefault("id", f"PVTF_{index}")
        node.setdefault("databaseId", 1000 + index)
    board["fields"]["totalCount"] = len(fields)
    for index, node in enumerate(board["views"]["nodes"], 1):
        node.setdefault("id", f"PVTV_{index}")
        node.setdefault("number", index)
    return board


def work_answer(cards: list, variables: dict, field: str = "Status") -> dict:
    """What GitHub answers to WORK_QUERY over `cards`, as measured on 2026-12-14: a filter by a field that
    does not exist selects nothing, negated or not, and a draft counts as an open issue."""
    def connection(filter_, first=100):
        chosen = []
        for card in cards:
            hits = []
            for sign, qualifier, values in normal(filter_):
                if qualifier == "is":
                    hits.append(values[0] in ("issue", card.get("state", "open")))
                elif qualifier == re.sub(r"\s+", "-", field).casefold():
                    hits.append(((card.get("column") or "").casefold() in values) != bool(sign))
                else:
                    hits.append(False)
            if all(hits):
                chosen.append(card)
        return {"totalCount": len(chosen), "nodes": [{
            "content": c.get("content", {"__typename": "Issue", "title": f'Card {c["n"]}',
                                         "url": f'https://github.com/acme/app/issues/{c["n"]}'}),
            "fieldValueByName": c.get("value", {"name": c["column"], "updatedAt": c.get("moved")} if c.get("column")
                                      else None)} for c in chosen[:first]]}

    return {"node": {"all": connection("", 1), "known": connection(variables["known"], 1),
                     "stalled": connection(variables["open"]),
                     "closed_outside_done": connection(variables["closed"])}}


class FakeGitHub:
    """A GitHub in memory behind post(): holds a board and cards, applies the writes it is sent to itself."""

    def __init__(self, board, cards=None, kind="Organization", org_fields=()):
        self.board, self.kind, self.org_fields = finish(copy.deepcopy(board)), kind, list(org_fields)
        self.cards = cards if cards is not None else {
            "C1": {"title": "acme/app#1", "values": {"Status": "Ready", "Estimate": 3}},
            "C2": {"title": "acme/app#2", "values": {"Status": "Backlog"}},
            "C3": {"title": "A draft", "values": {"Status": "Done", "Estimate": 5}}}
        self.writes, self.reads, self.requests, self.refuse, self.forbidden = 0, 0, [], [], False
        self.down_at = self.read_down_after = self.after_write = self.before_read = None
        self.cards_down = self.org_refused = False

    def __call__(self, path, body):
        query = body.get("query", "") if path == "graphql" else ""
        if "delete" in query.lower() or "updateProjectV2Field(" in query:
            self.forbidden = True
        if path == "graphql" and not query.lstrip().startswith("mutation"):
            self.reads += 1
            return self.read(query, body["variables"])
        self.writes += 1
        self.requests.append((path, body))
        if self.down_at == self.writes:
            raise BoardError("gh did not answer")
        if any(word in json.dumps(body) for word in self.refuse):
            raise Refused("GitHub said no")
        answer = self.write(path, body)
        if self.after_write:
            self.after_write(self)
        return answer

    def read(self, query, variables):
        if "issueFields" in query:
            if self.org_refused:
                raise Refused("Could not resolve to an Organization")
            return {"organization": {"issueFields": {"nodes": self.org_fields}}}
        if "closed_outside_done" in query:
            return work_answer([], variables)
        if "items(first" in query:
            if self.cards_down:
                raise BoardError("gh did not answer")
            return {"node": {"items": {"totalCount": len(self.cards), "pageInfo": {"hasNextPage": False},
                                       "nodes": [self.item(i, c) for i, c in self.cards.items()]}}}
        if self.before_read:
            self.before_read(self)
        if self.read_down_after is not None and self.writes >= self.read_down_after:
            raise BoardError("gh did not answer")
        return {"repositoryOwner": {"__typename": self.kind, "projectV2": copy.deepcopy(self.board)}}

    @staticmethod
    def item(ident, card):
        values = [{"__typename": "Value", "number" if isinstance(v, int) else "text": v, "field": {"name": k}}
                  for k, v in card["values"].items()]
        return {"id": ident, "content": {"url": card["title"]},
                "fieldValues": {"totalCount": len(values) + 1,
                                "nodes": values + [{"__typename": "ProjectV2ItemFieldLabelValue"}]}}

    def names_of_ids(self, ids, key="id"):
        by = {f[key]: f["name"] for f in self.board["fields"]["nodes"]}
        return [by[i] for i in ids]

    def view_node(self, number, name, layout, filter_, visible, sort=(), group=(), columns=()):
        def conn(nodes):
            return {"totalCount": len(nodes), "nodes": nodes}

        return {"id": f"PVTV_{number}", "number": number, "name": name, "layout": layout, "filter": filter_,
                "fields": conn([{"name": n} for n in visible]),
                "sortByFields": conn([{"direction": d.upper(), "field": {"name": n}} for n, d in sort]),
                "groupByFields": conn([{"name": n} for n in group]),
                "verticalGroupByFields": conn([{"name": n} for n in columns])}

    def write(self, path, body):
        board = self.board
        if path != "graphql":
            if path != f'{"orgs" if self.kind == "Organization" else "users"}/acme/projectsV2/1/views':
                raise Refused("Not Found")
            closed = next(f["databaseId"] for f in board["fields"]["nodes"] if f["name"] == "Closed")
            if closed in body.get("visible_fields", []):
                raise Refused("Field validation errors ({'unsupported_ids': [%s]})" % closed)
            number = max(v["number"] for v in board["views"]["nodes"]) + 1
            board["views"]["nodes"].append(self.view_node(
                number, body["name"], {"board": "BOARD_LAYOUT", "table": "TABLE_LAYOUT"}[body["layout"]],
                body.get("filter", ""), self.names_of_ids(body.get("visible_fields", []), "databaseId"),
                [(self.names_of_ids([i], "databaseId")[0], d) for i, d in body.get("sort_by", [])],
                self.names_of_ids(body.get("group_by", []), "databaseId"),
                self.names_of_ids(body.get("vertical_group_by", []), "databaseId")))
            board["views"]["totalCount"] = len(board["views"]["nodes"])
            return {"node_id": f"PVTV_{number}", "number": number, "name": body["name"]}
        query, given = body["query"], body["variables"]["input"]
        if "updateProjectV2View(" in query:
            view = next(v for v in board["views"]["nodes"] if v["id"] == given["viewId"])
            view.update({k: given[k] for k in ("name", "layout", "filter") if k in given})
            if "configuration" in given:
                names = self.names_of_ids(given["configuration"]["visibleFieldIds"])
                view["fields"] = {"totalCount": len(names), "nodes": [{"name": n} for n in names]}
            shown_keys = ("name", "layout", "filter", "fields")
            return {"updateProjectV2View": {"projectV2View": {k: view[k] for k in shown_keys}}}
        if "updateProjectV2(" in query:
            key = "shortDescription" if "shortDescription" in given else "readme"
            board[key] = given[key]
            return {"updateProjectV2": {"projectV2": {key: given[key]}}}
        fields = board["fields"]["nodes"]
        number = len(fields) + 1
        if "createProjectV2IssueField(" in query:
            org = next(o for o in self.org_fields if o["id"] == given["issueFieldId"])
            node = {"name": org["name"], "dataType": "NUMBER" if "Number" in org["__typename"] else "SINGLE_SELECT"}
            if node["dataType"] == "SINGLE_SELECT":
                node["options"] = []
            root = "createProjectV2IssueField"
        else:
            node = {"name": given["name"], "dataType": given["dataType"]}
            if given["dataType"] == "SINGLE_SELECT":
                node["options"] = [{"name": o["name"]} for o in given.get("singleSelectOptions", [])]
            root = "createProjectV2Field"
        fields.append({**node, "id": f"PVTF_{number}", "databaseId": 1000 + number})
        board["fields"]["totalCount"] = len(fields)
        return {root: {"projectV2Field": {"name": node["name"], "dataType": node["dataType"]}}}


def selftest() -> int:
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    try:
        standard, move = load_standard(), mover()
    except BoardError as error:
        print(f"selftest FAILED: {error}")
        return 1
    plain = names_of(standard, None)

    class Fake:
        """Answers `graphql` from memory and counts the queries."""

        def __init__(self, board=None, owner=True, down=False, cards=(), work=None, field="Status"):
            self.board, self.owner, self.down, self.queries = board, owner, down, 0
            self.cards, self.work, self.field = list(cards), work, field

        def __call__(self, query, variables):
            self.queries += 1
            if self.down:
                raise move.BoardError("gh did not answer")
            if "closed_outside_done" in query:
                if isinstance(self.work, Exception):
                    raise self.work
                return self.work if self.work is not None else work_answer(self.cards, variables, self.field)
            return {"repositoryOwner": {"projectV2": self.board} if self.owner else None}

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve() / "app"
        (root / ".git").mkdir(parents=True)
        (root / ".github").mkdir()
        config = root / ".github" / "backlog.yml"
        base = "version: 1\nrepo: acme/app\nproject:\n  owner: acme\n  number: 1\n"
        noon = datetime(2026, 12, 14, 12, tzinfo=timezone.utc)

        def attempt(board, arg=None, extra="", start=root, write=True, **flags):
            if write:
                config.write_text(base + extra, encoding="utf-8")
            lines, fake = [], Fake(board, **flags)
            code = run_check(arg, start, fake, lines.append, now=noon)
            return code, "\n".join(lines), fake

        def bent(change):
            board = build(standard, plain)
            change(board)
            return board

        def view_of(board, name):
            return next(v for v in board["views"]["nodes"] if v["name"] == name)

        def field_of(board, name):
            return next(f for f in board["fields"]["nodes"] if f["name"] == name)

        code, said, _ = attempt(build(standard, plain))
        check("the standard board passes with exit 0 and prints the eye list",
              code == 0 and "in the standard" in said and "check by eye" in said and "Type is shown" in said
              and "Urgent, High, Medium and Low" in said)

        # GitHub's default views
        def defaults(board):
            board["views"] = {"totalCount": 5, "nodes": [
                {"name": n, "layout": "BOARD_LAYOUT" if n in ("Backlog", "My items") else "TABLE_LAYOUT",
                 "filter": "", "fields": {"totalCount": 1, "nodes": [{"name": "Title"}]},
                 "sortByFields": {"totalCount": 0, "nodes": []}, "groupByFields": {"totalCount": 0, "nodes": []},
                 "verticalGroupByFields": {"totalCount": 0, "nodes": []}}
                for n in ("Backlog", "Priority board", "Team items", "Roadmap", "My items")]}
        code, said, _ = attempt(bent(defaults))
        check("GitHub's default views: Backlog and Priority board differ, Up next and Delivered missing, no broken",
              code == 1 and "0 broken, 4 different" in said and "view Up next missing" in said
              and "view Delivered missing" in said and "view Backlog differs" in said
              and "view Priority board differs" in said)
        check("a view that differs says what the difference causes, not that the view is missing",
              "does not show exactly what is left to do" in said and "has no board to read" not in said)

        def poor(board):
            board["fields"]["nodes"] = [f for f in board["fields"]["nodes"] if f["name"] != "Priority"]
            board["fields"]["totalCount"] -= 1
            for flow in board["workflows"]["nodes"][:5]:
                flow["enabled"] = False
        code, said, _ = attempt(bent(poor))
        check("no Priority and five automations off: 6 broken, listed before the views",
              code == 1 and "6 broken" in said and said.count("broken: ") == 6)
        board = bent(poor)
        board["views"]["nodes"].pop(0)
        board["views"]["totalCount"] -= 1
        code, said, _ = attempt(board)
        check("broken ones come before the different ones", said.index("different: view") > said.rindex("broken: "))

        def more(board):
            board["views"]["nodes"].append({**view_of(board, "Mine"), "name": "Another"})
            board["views"]["totalCount"] += 1
            board["fields"]["nodes"].append({"name": "Team", "dataType": "TEXT"})
            board["fields"]["totalCount"] += 1
            board["workflows"]["nodes"].append({"name": "Another flow", "enabled": True})
            board["workflows"]["totalCount"] += 1
        check("extra views, fields, automations and visible fields are silent",
              attempt(bent(more))[0] == 0)

        code, said, _ = attempt(bent(lambda b: field_of(b, "Status")["options"].append({"name": "Blocked"})))
        check("an extra column is different, with its cause",
              code == 1 and "0 broken, 1 different" in said and "extra column Blocked" in said
              and "do not know how to move a card" in said)
        code, said, _ = attempt(bent(lambda b: field_of(b, "Status").update(
            options=[o for o in field_of(b, "Status")["options"] if o["name"] != "Ready"])))
        check("a missing column is broken", code == 1 and "1 broken, 0 different" in said
              and "column Ready missing" in said)
        code, said, _ = attempt(bent(lambda b: field_of(b, "Status")["options"].reverse()))
        check("columns out of order are different", code == 1 and "0 broken, 1 different" in said
              and "columns out of order" in said)
        code, said, _ = attempt(bent(lambda b: field_of(b, "Estimate").update(dataType="TEXT")))
        check("a field of another type is broken", code == 1 and "1 broken" in said
              and "field Estimate has another type" in said)

        def no_status(board):
            board["fields"]["nodes"] = [f for f in board["fields"]["nodes"] if f["name"] != "Status"]
            board["fields"]["totalCount"] -= 1
        code, said, _ = attempt(bent(no_status))
        check("a missing Status field is one broken deviation, not six",
              code == 1 and "1 broken, 0 different" in said)
        code, said, _ = attempt(bent(lambda b: field_of(b, "Size").update(options=[{"name": "S"}, {"name": "M"}])))
        check("other Size options are different", code == 1 and "0 broken, 1 different" in said
              and "field Size has other options" in said)

        def empty(board):
            board["readme"], board["shortDescription"] = "  ", None
        code, said, _ = attempt(bent(empty))
        check("an empty README and description are different",
              code == 1 and "0 broken, 2 different" in said)

        def reshuffled(board):
            view_of(board, "Up next")["filter"] = ' STATUS:ready,backlog '
            view_of(board, "Backlog")["filter"] = '-status:"Done"'
        check("a filter equal by meaning passes", attempt(bent(reshuffled))[0] == 0)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Up next").update(filter="status:Backlog")))
        check("a filter that differs by meaning is different, and the lag note is not added",
              code == 1 and "view Up next differs in filter" in said and "lag" not in said)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Backlog")["groupByFields"]["nodes"].append(
            {"name": "Size"})))
        check("a grouping where the standard has none is different, with the lag note",
              code == 1 and "view Backlog differs in grouping" in said and "may lag" in said)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Priority board")["sortByFields"]["nodes"].append(
            {"direction": "ASC", "field": {"name": "Size"}})))
        check("a sort on the Priority board is different", code == 1 and "differs in sort" in said)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Backlog").update(layout="TABLE_LAYOUT")))
        check("another layout is different", code == 1 and "layout: BOARD_LAYOUT" in said)
        def no_closed(board):
            shown = view_of(board, "Delivered")["fields"]
            shown["nodes"] = [n for n in shown["nodes"] if n["name"] != "Closed"]
            shown["totalCount"] = len(shown["nodes"])
        code, said, _ = attempt(bent(no_closed))
        check("a missing visible field is different", code == 1 and "lacks Closed" in said)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Delivered")["groupByFields"]["nodes"].append(
            {"name": "Status"})))
        check("Delivered grouped by Status is different, with the lag note and where to click",
              code == 1 and "view Delivered differs in grouping" in said and "grouping: none" in said
              and "may lag" in said)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Delivered")["sortByFields"]["nodes"].__setitem__(
            0, {"direction": "ASC", "field": {"name": "Closed"}})))
        check("Delivered in ascending order is different: expected Closed DESC, found Closed ASC",
              code == 1 and "view Delivered differs in sort" in said and "sort: Closed DESC" in said
              and "sort: Closed ASC" in said)
        code, said, _ = attempt(bent(lambda b: view_of(b, "Delivered")["sortByFields"].update(nodes=[], totalCount=0)))
        check("Delivered with no order at all is different", code == 1 and "sort: none" in said)
        code, said, _ = attempt(bent(lambda b: None))
        check("the order of Delivered is not on the check-by-eye list, and Type, the limit and the sum stay",
              code == 0 and "closing date" not in said and "Type is shown" in said and "limit of the" in said
              and "sum of" in said)
        code, said, _ = attempt(bent(lambda b: field_of(b, "Priority").update(options=[])))
        check("Priority with no options passes", code == 0)

        renamed = {**plain, "ready": "Next up", "default": "Todo", "priority": "Urgency"}
        board_r = build(standard, renamed)
        extra = ("columns:\n  ready: \"Next up\"\ndefaults:\n  status: Todo\nfields:\n  priority: Urgency\n")
        code, said, _ = attempt(board_r, extra=extra)
        check("renamed columns and fields pass, filters included, with a quoted value",
              code == 0 and '"Next up"' in "\n".join(v["filter"] for v in board_r["views"]["nodes"])
              and "Urgency options" in said)
        code, said, _ = attempt(board_r)
        check("the same board without the rename config does not pass", code == 1 and "broken" in said)
        code, said, _ = attempt(board_r, arg="acme/1", extra=extra)
        check("--board of the configured board uses the config's names", code == 0)
        code, said, _ = attempt(board_r, arg="Other/2", extra=extra)
        check("--board of another board ignores the config's renames", code == 1)
        code, said, _ = attempt(build(standard, plain), arg="ACME/1", extra=extra)
        check("the owner is compared casefolded", code == 1 and "Next up" in said)

        # not checked
        for label, board, flags in [("a null board", None, {}), ("a null owner", None, {"owner": False}),
                                     ("gh down", build(standard, plain), {"down": True})]:
            code, said, _ = attempt(board, **flags)
            check(f"{label} is not checked, exit 3, never 'in the standard'",
                  code == 3 and said.startswith("not checked: ") and "in the standard" not in said)
        cut = build(standard, plain)
        cut["views"]["totalCount"] = 51
        code, said, _ = attempt(cut)
        check("a truncated page is not checked", code == 3 and "cut short" in said and "in the standard" not in said)
        nulled = build(standard, plain)
        nulled["workflows"]["nodes"][0] = None
        code, said, _ = attempt(nulled)
        check("a null node is not checked", code == 3 and "in the standard" not in said)
        deep = build(standard, plain)
        view_of(deep, "Backlog")["sortByFields"]["totalCount"] = 11
        code, said, _ = attempt(deep)
        check("a truncated sub-list of a view is not checked", code == 3)
        config.unlink()
        code, said, _ = attempt(build(standard, plain), write=False)
        check("no config and no --board is not checked", code == 3 and "no backlog config" in said)
        code, said, _ = attempt(build(standard, plain), arg="acme/1", write=False)
        check("--board without any config is checked", code == 0)
        config.write_text("project: {}\n", encoding="utf-8")
        code, said, _ = attempt(build(standard, plain), arg="acme/1", write=False)
        check("--board with a broken config is checked", code == 0)
        code, said, _ = attempt(build(standard, plain), write=False)
        check("a broken config without --board is not checked", code == 3)

        for value in ("off", "OFF", "false", "No"):
            code, said, fake = attempt(build(standard, plain), extra=f"board_standard: {value}\n")
            check(f"board_standard: {value} is not checked, says it is off, and makes no query",
                  code == 3 and "turned off in the configuration" in said and fake.queries == 0
                  and "in the standard" not in said)
        code, said, fake = attempt(build(standard, plain), arg="acme/1", extra="board_standard: off\n")
        check("the off key is ignored with --board", code == 0 and fake.queries == 2)
        code, said, fake = attempt(build(standard, plain), extra="board_standard: on\n")
        check("any other value of the key checks", code == 0)

        for bad in ("acme", "acme/x", "acme/1/2", "/3", ""):
            code, said, fake = attempt(build(standard, plain), arg=bad)
            check(f"malformed --board '{bad}' is a usage error", code == 2 and fake.queries == 0)

        # ── cards ──
        def card(n, column, days=0, state="open", **more):
            moved = (noon - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
            return {"n": n, "column": column, "state": state, "moved": moved, **more}

        def second(said):
            return said.splitlines()[1]

        clean = build(standard, plain)
        idle = [card(1, "Backlog", 90), card(2, "Ready", 90), card(3, "Done", 90, "closed")]
        code, said, fake = attempt(clean, cards=idle)
        check("no card to report: the second line says zero and zero, there is no list, and the cards cost one query",
              code == 0 and second(said) == "cards: 0 stalled, 0 closed outside Done" and "  - acme/app" not in said
              and "stalled (open" not in said and fake.queries == 2)
        code, said, _ = attempt(clean, cards=idle + [card(8, "In progress", 8), card(6, "In progress", 6),
                                                     card(40, "In review", 40)])
        check("8 days in a column is listed and 6 is not, the oldest first, with number, title, column and days",
              "cards: 2 stalled, 0 closed" in second(said) and "app#6 " not in said
              and said.index('  - acme/app#40 "Card 40", In review, 40 days')
              < said.index('  - acme/app#8 "Card 8", In progress, 8 days'))
        check("stalled cards leave the board in the standard, with exit 0",
              code == 0 and said.splitlines()[0].endswith("in the standard"))
        check("the limit is 7 days sharp: not at it, yes one minute past it",
              "cards: 1 stalled" in attempt(clean, cards=[card(1, "In review", 7),
                                                          card(2, "In review", 7 + 1 / 1440)])[1])
        for label, value in (("no date", {"name": "In review"}), ("a date that is not one", {
                "name": "In review", "updatedAt": "soon"}), ("a date with no zone", {
                    "name": "In review", "updatedAt": "2026-12-14T00:00:00"}), ("no value at all", None)):
            code, said, _ = attempt(clean, cards=[card(1, "In review", value=value), card(2, "In review", 9)])
            check(f"a card with {label} is listed with the time unknown, after the dated ones",
                  code == 0 and "cards: 2 stalled" in second(said) and "time unknown" in said
                  and said.index("app#2 ") < said.index("app#1 "))
        code, said, _ = attempt(clean, cards=[card(1, "In progress", 0, "closed"), card(2, "In review", 30, "closed"),
                                              card(3, None, 0, "closed")])
        check("a closed issue outside Done has its own list, whatever the time and with no column, and is not stalled",
              code == 0 and second(said) == "cards: 0 stalled, 3 closed outside Done"
              and "closed outside Done:" in said and "app#1 " in said and "no column, time unknown" in said)
        code, said, _ = attempt(clean, cards=[
            card(1, "In progress", 9, content={"__typename": "DraftIssue", "title": "An idea"}),
            card(2, "In progress", 9, content={"__typename": "PullRequest", "title": "A change",
                                               "url": "https://github.com/acme/app/pull/2"}),
            card(3, "In progress", 9, content=None)])
        check("a draft, a pull request and a card this account cannot see are listed, with no traceback",
              "cards: 3 stalled" in second(said) and 'draft "An idea"' in said and 'acme/app#2 "A change"' in said
              and "a card this account cannot see, In progress, 9 days" in said)
        moved_names = {**plain, "in_progress": "Doing now", "review": "Check", "default": "Todo"}
        moved_extra = 'columns:\n  in_progress: "Doing now"\n  review: Check\ndefaults:\n  status: Todo\n'
        code, said, _ = attempt(build(standard, moved_names), extra=moved_extra,
                                cards=[card(1, "Doing now", 9), card(2, "Check", 9), card(3, "Todo", 9)])
        check("renamed columns are the ones read, with a name that needs quotes",
              code == 0 and "cards: 2 stalled" in second(said) and "Doing now, 9 days" in said)
        stage_names, stage_extra = {**plain, "status": "Work Stage"}, 'fields:\n  status: "Work Stage"\n'
        stage_cards = [card(1, "In progress", 9)]
        code, said, _ = attempt(build(standard, stage_names), extra=stage_extra, cards=stage_cards, field="Work Stage")
        check("a renamed Status field gives its name to the filter", "cards: 1 stalled" in second(said))
        code, said, _ = attempt(build(standard, stage_names), extra=stage_extra, cards=stage_cards, field="Status")
        check("a filter GitHub does not understand is not checked, never zero, and the board is still compared",
              code == 0 and second(said).startswith("cards: not checked: ") and "0 stalled" not in said
              and "in the standard" in said.splitlines()[0])
        for label, answer in (("gh down", move.BoardError("gh did not answer")), ("no node", {"node": None}),
                              ("a list that is missing", {"node": {"all": {"totalCount": 1}, "known": {"totalCount": 1}}}),
                              ("a null card", {"node": {**work_answer(stage_cards, {
                                  "known": "", "open": "", "closed": ""})["node"],
                                  "stalled": {"totalCount": 1, "nodes": [None]}}})):
            code, said, _ = attempt(bent(empty), work=answer)
            check(f"cards not read ({label}): it says so, and the rest of the report and its exit status stand",
                  code == 1 and second(said).startswith("cards: not checked: ") and "0 broken, 2 different" in said
                  and "check by eye" in said and "the board has no README" in said)
        for name in ("In progress", "In review", "Done"):
            code, said, _ = attempt(bent(lambda b, name=name: field_of(b, "Status").update(
                options=[o for o in field_of(b, "Status")["options"] if o["name"] != name])), cards=stage_cards)
            check(f"a board with no column {name}: the cards are not checked, never zero",
                  code == 1 and second(said) == f"cards: not checked: the board has no column named {name}")
        check("a date ahead of this clock is zero days, not a negative number",
              "Ready, 0 days" in attempt(clean, cards=[card(1, "Ready", -2, "closed")])[1])
        code, said, _ = attempt(clean, cards=[card(n, "In review", 9) for n in range(1, 131)]
                                + [card(n, "Ready", 1, "closed") for n in range(200, 340)])
        check("more cards than one page: at least, and both lists say they are not complete",
              second(said) == "cards: at least 100 stalled, 140 closed outside Done"
              and "only 100 of 130 cards were read" in said and "only 100 of 140 cards were read" in said)
        code, said, _ = attempt(clean, cards=[card(n, "In review", 1) for n in range(1, 131)])
        check("a cut list with nothing stalled in it is never a plain zero",
              "at least 0 stalled" in second(said) and "only 100 of 130" in said)
        check("the limit is the one in the standard file", standard["stalled_after_days"] == 7)

        # ── --apply ──
        check("two views with the name of a standard one: the closest to the standard is judged",
              attempt(bent(lambda b: b["views"]["nodes"].insert(
                  0, {**view_of(b, "Backlog"), "filter": "label:x"})))[0] == 0)
        check("the report says where to click for each item to check by eye",
              "      where: in each view: the View button" in attempt(build(standard, plain))[1])

        fakes, slept, runs, blocker = [], [], [0], Path(tmp) / "blocker"
        blocker.write_text("a file, not a folder", encoding="utf-8")

        def go(fake, approve=None, arg=None, extra="", state=None, apply=True):
            config.write_text(base + extra, encoding="utf-8")
            runs[0] += 1
            lines = []
            code = run_check(arg, root, None, lines.append, apply=apply, approve=approve, post=fake,
                             sleep=slept.append, state_dir=state or Path(tmp) / f"state{runs[0]}")
            return code, "\n".join(lines)

        def code_in(text):
            found = re.search(r"--approve (\w{8})", text)
            return found[1] if found else None

        def both(fake, **kw):
            """The list, then the approved call: (code of the list, its text, code of the apply, its text)."""
            first, said1 = go(fake, **kw)
            second, said2 = go(fake, approve=code_in(said1), **kw)
            return first, said1, second, said2

        def recheck(fake):
            lines = []
            code = run_check("acme/1", root, lambda q, v: fake("graphql", {"query": q, "variables": v}), lines.append)
            return code, "\n".join(lines)

        def order_only(fake):
            """True when the only deviation left is the order (and grouping) of Delivered: the click the script never makes."""
            code, text = recheck(fake)
            return (code == 1 and "0 broken, 1 different" in text and "view Delivered differs in" in text
                    and "differs in sort" in text)

        def made(board, **kw):
            fake = FakeGitHub(board, **kw)
            fakes.append(fake)
            return fake

        def without(board, *names):
            board["views"]["nodes"] = [v for v in board["views"]["nodes"] if v["name"] not in names]
            board["views"]["totalCount"] = len(board["views"]["nodes"])

        def github_default(board, *which):
            nodes = []
            for gh in standard["github_views"]:
                if gh["name"] in which:
                    nodes.append({"name": gh["name"], "layout": gh["layout"], "filter": "",
                                  "fields": {"totalCount": len(gh["visible"]),
                                             "nodes": [{"name": n} for n in gh["visible"]]},
                                  "sortByFields": {"totalCount": len(gh["sort"]), "nodes": [
                                      {"direction": x.rsplit(" ", 1)[1], "field": {"name": x.rsplit(" ", 1)[0]}}
                                      for x in gh["sort"]]},
                                  "groupByFields": {"totalCount": len(gh["group"]),
                                                    "nodes": [{"name": n} for n in gh["group"]]},
                                  "verticalGroupByFields": {"totalCount": len(gh["columns"]),
                                                            "nodes": [{"name": n} for n in gh["columns"]]}})
            nodes += [{**nodes[0], "name": n, "layout": "ROADMAP_LAYOUT" if n == "Roadmap" else "BOARD_LAYOUT",
                       "filter": "assignee:@me" if n == "My items" else ""} for n in ("Roadmap", "My items")]
            board["views"] = {"totalCount": len(nodes), "nodes": nodes}
            finish(board)
            for index, node in enumerate(nodes, 1):
                node["id"], node["number"] = f"PVTV_{index}", index

        # the list comes first, and writes nothing
        fake = made(bent(lambda b: github_default(b, "Backlog", "Priority board", "Team items")))
        c1, t1 = go(fake)
        check("the list shows changes, screen items, kept views, a code, and writes nothing",
              c1 == 1 and fake.writes == 0 and "changes:" in t1 and "1. " in t1 and code_in(t1)
              and "on the screen" in t1
              and "nothing was changed. To apply: python3 " in t1 and "--apply --approve " in t1
              and "check-board.py" in t1)
        check("the list names the view it changes, its filter and fields, and the view it creates",
              'change the view "Team items"' in t1 and 'into "Delivered"' in t1 and 'create the view "Up next"' in t1
              and "filter: status:Backlog,Ready" in t1 and "Closed" in t1)
        check("the views outside the standard are kept and listed with where to delete them",
              'view "Roadmap": kept, outside the standard; it can be deleted by hand' in t1
              and 'view "My items"' in t1 and "the arrow beside the name of the view" in t1)
        check("the same board gives the same code", code_in(go(fake)[1]) == code_in(t1))
        c, t = go(fake, approve="00000000")
        check("a stale code writes nothing, says so and shows the new list",
              c == 1 and fake.writes == 0 and "changed since the code was shown; nothing was written" in t
              and code_in(t) == code_in(t1))
        later = made(fake.board)
        c1, t1 = go(later)
        later.board["shortDescription"] = "Edited meanwhile"
        c, t = go(later, approve=code_in(t1))
        check("a board edited after the list makes the code stale",
              c == 1 and later.writes == 0 and "changed since" in t)

        # GitHub's default views, applied
        fake = made(bent(lambda b: github_default(b, "Backlog", "Priority board", "Team items")))
        c1, t1, c2, t2 = both(fake)
        check("the default views are corrected: exit 0, and only the order of Delivered is left for the screen",
              c2 == 0 and order_only(fake) and "its order (Closed DESC)" in t1)
        missing = made(bent(lambda b: without(b, "Delivered")))
        both(missing)
        closed_id = next(f["databaseId"] for f in missing.board["fields"]["nodes"] if f["name"] == "Closed")
        check("a missing Delivered is created without an order by Closed, which GitHub refuses",
              any(body["name"].startswith("Delivered") for _, body in missing.requests)
              and not any(closed_id in [s[0] for s in body.get("sort_by", [])] for _, body in missing.requests))
        for label, bend in (("another order", lambda b: view_of(b, "Delivered")["sortByFields"]["nodes"].__setitem__(
                                 0, {"direction": "ASC", "field": {"name": "Closed"}})),
                            ("a grouping", lambda b: view_of(b, "Delivered")["groupByFields"]["nodes"].append(
                                 {"name": "Status"}))):
            wrong = made(bent(bend))
            c1, t1 = go(wrong)
            check(f"Delivered with {label}: --apply writes nothing and sends it to the screen with the view address",
                  c1 == 0 and wrong.writes == 0 and "nothing the API can correct" in t1
                  and "differs in" in t1 and "/views/" in t1)
        check("Roadmap and My items are kept as they were",
              {"Roadmap", "My items"} <= {v["name"] for v in fake.board["views"]["nodes"]})
        check("a view is adjusted, never replaced: Team items became Delivered, with Closed",
              "Team items" not in {v["name"] for v in fake.board["views"]["nodes"]}
              and "Closed" in [n["name"] for n in next(v for v in fake.board["views"]["nodes"]
                                                       if v["name"] == "Delivered")["fields"]["nodes"]])
        check("the copy is saved with the cards, 0600 in a 0700 folder, and its path is printed",
              any(Path(m).is_file() and oct(Path(m).stat().st_mode & 0o777) == "0o600"
                  and oct(Path(m).parent.stat().st_mode & 0o777) == "0o700"
                  and set(json.loads(Path(m).read_text())) == {"board", "cards"}
                  for m in re.findall(r"saved in (\S+)", t2)) and "cards compared: 3" in t2)
        writes = fake.writes
        c, t = go(fake)
        c3, t3 = go(fake, approve="deadbeef")
        check("a second run has nothing to approve and writes nothing, with or without a code",
              c == 0 and c3 == 0 and fake.writes == writes and "nothing" not in "".join(
                  l for l in t.splitlines() if l.startswith("changes:")) and "To apply" not in t + t3)
        check("Up next is created by REST under orgs/",
              any(path == "orgs/acme/projectsV2/1/views" and body["name"] == "Up next" for path, body in fake.requests))

        # a view the person changed keeps its place; a new one is made beside it
        fake = made(bent(lambda b: view_of(b, "Backlog").update(filter="label:mine")))
        c1, t1, c2, t2 = both(fake)
        backlogs = [v for v in fake.board["views"]["nodes"] if v["name"] == "Backlog"]
        check("a changed Backlog stays as it is and a standard one is created beside it",
              c2 == 0 and len(backlogs) == 2 and backlogs[0]["filter"] == "label:mine"
              and "keeps its name" in t1 and recheck(fake)[0] == 0)
        w = fake.writes
        check("a second run does not create another one", go(fake)[0] == 0 and fake.writes == w)

        # Delivered as a previous standard left it: only its filter is written
        def left_by(index):
            """Bend Delivered into previous_views[index], with Labels visible too, which is never a change."""
            def bend(board):
                spec, view = standard["previous_views"][index], view_of(board, "Delivered")
                view["filter"] = spec["filter"].format_map(plain)
                view["sortByFields"] = {"totalCount": len(spec["sort"]), "nodes": [
                    {"direction": s["direction"], "field": {"name": s["field"]}} for s in spec["sort"]]}
                view["groupByFields"] = {"totalCount": len(spec["group"]), "nodes": [
                    {"name": plain[g]} for g in spec["group"]]}
            return bend

        def delivered(fake):
            return [v for v in fake.board["views"]["nodes"] if v["name"] == "Delivered"]

        fake = made(bent(left_by(0)))
        was = copy.deepcopy(delivered(fake)[0])
        c0, t0 = recheck(fake)
        c1, t1, c2, t2 = both(fake)
        check("the previous Delivered is different only in its filter",
              c0 == 1 and "0 broken, 1 different" in t0 and "view Delivered differs in filter" in t0)
        check("it is corrected in place: one Delivered, the new filter, the same order, fields and layout, in the standard",
              c2 == 0 and delivered(fake) == [{**was, "filter": "status:Done reason:completed"}]
              and recheck(fake)[0] == 0)
        check("the write carries the view and the filter, and nothing else",
              [set(body["variables"]["input"]) for _, body in fake.requests] == [{"viewId", "filter"}])
        check("the list names the two filters, and does not send the order to the screen",
              "from status:Done to status:Done reason:completed" in t1 and "its order (" not in t1
              and "view Delivered differs" not in t1)
        w = fake.writes
        check("a second run after it has nothing to write", go(fake)[0] == 0 and fake.writes == w)
        for index, label, groups in ((1, "with no order yet", []), (2, "still grouped by Status", ["status"])):
            check(f"the standard describes a Delivered {label}", (standard["previous_views"][index]["sort"],
                                                                  standard["previous_views"][index]["group"]) == ([], groups))
            fake = made(bent(left_by(index)))
            c1, t1, c2, t2 = both(fake)
            check(f"a Delivered --apply left {label}: filter corrected, no second one, the rest goes to the screen",
                  c1 == 1 and c2 == 0 and len(delivered(fake)) == 1 and order_only(fake)
                  and "view Delivered differs in sort" in t1 and "/views/4: View button" in t1)
        for label, bend in (("another filter", lambda v: v.update(filter="status:Done label:x")),
                            ("another order", lambda v: v["sortByFields"]["nodes"].__setitem__(
                                0, {"direction": "ASC", "field": {"name": "Closed"}})),
                            ("a grouping", lambda v: v["groupByFields"].update(
                                totalCount=1, nodes=[{"name": "Size"}])),
                            ("a field hidden", lambda v: v.update(fields={
                                "totalCount": 1, "nodes": [{"name": "Title"}]}))):
            board = bent(left_by(0))
            bend(view_of(board, "Delivered"))
            fake = made(board)
            was = copy.deepcopy(delivered(fake)[0])
            c1, t1, c2, t2 = both(fake)
            check(f"a Delivered the person changed ({label}) is not touched",
                  c2 == 0 and delivered(fake)[0] == was and len(delivered(fake)) == 2 and "keeps its name" in t1)
        board = bent(left_by(0))
        board["views"]["nodes"].insert(0, {**copy.deepcopy(view_of(board, "Delivered")), "filter": "label:mine"})
        board["views"]["totalCount"] += 1
        for number, node in enumerate(board["views"]["nodes"], 1):
            node.update(id=f"PVTV_{number}", number=number)
        fake = made(board)
        c1, t1, c2, t2 = both(fake)
        check("beside a Delivered of the person, the previous one is the one corrected, and none is added",
              c2 == 0 and [v["filter"] for v in delivered(fake)] == ["label:mine", "status:Done reason:completed"]
              and recheck(fake)[0] == 0 and t1.count('view "Delivered" keeps its name') == 1
              and 'view "Delivered": kept' not in t1)
        board = bent(lambda b: view_of(b, "Delivered")["sortByFields"].update(nodes=[], totalCount=0))
        other = bent(left_by(0))
        board["views"]["nodes"].append({**view_of(other, "Delivered"), "id": "PVTV_90", "number": 90})
        board["views"]["totalCount"] += 1
        fake = made(board)
        c1, t1 = go(fake)
        check("a Delivered of this standard that only lacks its order goes to the screen, with a previous one beside it",
              c1 == 0 and fake.writes == 0 and "view Delivered differs in sort" in t1 and "changes:" not in t1)
        for label, spoil in (("another filter", {"filter": "is:open"}), ("another name", {"name": "X"}),
                             ("fewer fields", {"fields": {"totalCount": 0, "nodes": []}})):
            fake = made(bent(left_by(0)))
            real = fake.write

            def spoiled_update(path, body, real=real, spoil=spoil):
                answer = real(path, body)
                answer["updateProjectV2View"]["projectV2View"].update(spoil)
                return answer
            fake.write = spoiled_update
            c1, t1, c2, t2 = both(fake)
            check(f"GitHub answering the correction with {label}: refused, exit 4",
                  c2 == 4 and "shows something else" in t2)

        # only the order, grouping or column field differs: the screen, never a write
        for label, bend in (("sort", lambda b: view_of(b, "Backlog")["sortByFields"]["nodes"].append(
                {"direction": "ASC", "field": {"name": "Size"}})),
                            ("grouping", lambda b: view_of(b, "Backlog")["groupByFields"]["nodes"].append(
                                {"name": "Size"})),
                            ("columns by", lambda b: view_of(b, "Backlog").update(
                                verticalGroupByFields={"totalCount": 0, "nodes": []}))):
            fake = made(bent(bend))
            c1, t1, c2, t2 = both(fake)
            check(f"a view that differs only in {label} goes to the screen, with no write",
                  c1 == 0 and c2 == 0 and fake.writes == 0 and f"view Backlog differs in {label}" in t1
                  and "/views/1: View button" in t1)

        # fields
        def no_priority(board):
            board["fields"]["nodes"] = [f for f in board["fields"]["nodes"] if f["name"] != "Priority"]
        link = [{"__typename": "IssueFieldSingleSelect", "name": "priority", "id": "IF_1"},
                {"__typename": "IssueFieldNumber", "name": "Size", "id": "IF_2"}]
        fake = made(bent(no_priority), org_fields=link)
        c1, t1, c2, t2 = both(fake)
        check("a missing Priority is linked from the organization's field", c2 == 0 and fake.writes == 1
              and "link the organization's field" in t1 and "createProjectV2IssueField" in fake.requests[0][1]["query"]
              and fake.requests[0][1]["variables"]["input"]["issueFieldId"] == "IF_1")
        fake = made(bent(no_priority), org_fields=[link[1]])
        c1, t1, c2, t2 = both(fake)
        created = fake.requests[0][1]["variables"]["input"]
        check("without one it is created with Urgent, High, Medium and Low (kind must match: a number is not a link)",
              c2 == 0 and fake.writes == 1 and created["name"] == "Priority" and created["dataType"] == "SINGLE_SELECT"
              and [o["name"] for o in created["singleSelectOptions"]] == ["Urgent", "High", "Medium", "Low"]
              and all(o["color"] == "GRAY" and o["description"] == "" for o in created["singleSelectOptions"])
              and "with the options Urgent, High, Medium, Low" in t1)
        fake = made(bent(no_priority), org_fields=link)
        fake.org_refused = True
        c1, t1 = go(fake)
        check("an organization's fields that GitHub refuses: a new field is listed, and says why",
              c1 == 1 and "could not be read" in t1 and "with the options" in t1)
        fake = made(bent(lambda b: (no_priority(b), field_of(b, "Estimate").update(dataType="TEXT"))), org_fields=link)
        c1, t1, c2, t2 = both(fake)
        check("a field of another type is not touched: it goes to the screen, and the other changes still go",
              c2 == 0 and fake.writes == 1 and "field Estimate has another type" in t1
              and "decide whether to rename it" in t1)
        fake = made(bent(lambda b: (no_priority(b), field_of(b, "Size").update(options=[{"name": "S"}]))), kind="User")
        c1, t1, c2, t2 = both(fake)
        check("on a personal account no organization query is made, and a Size with other options stays",
              c2 == 0 and "issueFields" not in "".join(r[1].get("query", "") for r in fake.requests)
              and fake.writes == 1 and "field Size has other options" in t1)
        fake = made(bent(lambda b: without(b, "Up next")), kind="User")
        c1, t1, c2, t2 = both(fake)
        check("on a personal account a view is created under users/ with the login, never orgs/",
              c2 == 0 and [path for path, _ in fake.requests] == ["users/acme/projectsV2/1/views"])
        fake = made(bent(lambda b: field_of(b, "Estimate").update(dataType="TEXT")))
        c1, t1, c2, t2 = both(fake)
        check("an empty list of changes: exit 0, the screen list, no copy and no write",
              c1 == 0 and c2 == 0 and fake.writes == 0 and "field Estimate has another type" in t1
              and not any(Path(m).exists() for m in re.findall(r"saved in (\S+)", t2)) and "saved in" not in t2)

        # columns and automations
        for label, bend, text in (
                ("a missing column", lambda b: field_of(b, "Status").update(
                    options=[o for o in field_of(b, "Status")["options"] if o["name"] != "Ready"]),
                 "column Ready missing"),
                ("an extra column", lambda b: field_of(b, "Status")["options"].append({"name": "Blocked"}),
                 "extra column"),
                ("columns out of order", lambda b: field_of(b, "Status")["options"].reverse(), "out of order"),
                ("an automation that is off", lambda b: b["workflows"]["nodes"][0].update(enabled=False),
                 "/workflows > Auto-add sub-issues to project")):
            fake = made(bent(bend))
            c1, t1, c2, t2 = both(fake)
            check(f"{label} goes to the screen with where to click, and nothing is written",
                  c1 == 0 and fake.writes == 0 and text in t1 and "      where: " in t1 and c2 == 0)

        # description and README
        def empty_text(board):
            board["shortDescription"], board["readme"] = None, ""
        fake = made(bent(lambda b: (empty_text(b), without(b, "Up next"))))
        c1, t1, c2, t2 = both(fake)
        check("an empty description and README are written with the text of the standard, shown in the list",
              c2 == 0 and fake.board["shortDescription"] == standard["description"]["text"]
              and "How to read this board" in fake.board["readme"] and "How to read this board" in t1
              and standard["description"]["text"] in t1 and recheck(fake)[0] == 0)
        fake = made(bent(lambda b: without(b, "Up next")))
        both(fake)
        check("a description and a README that exist are not written over",
              fake.board["shortDescription"] == "A board." and fake.board["readme"] == "# Read me"
              and not any("updateProjectV2(" in r[1].get("query", "") for r in fake.requests))
        renamed_names = {**plain, "ready": "Next up", "in_progress": "Doing", "default": "Todo", "priority": "Urgency"}
        renamed_board = build(standard, renamed_names)
        empty_text(renamed_board)
        fake = made(renamed_board)
        c1, t1, c2, t2 = both(fake, extra='columns:\n  ready: "Next up"\n  in_progress: Doing\n'
                                           "defaults:\n  status: Todo\nfields:\n  priority: Urgency\n")
        check("the README is written with the names of this board's columns",
              c2 == 0 and "| Next up |" in fake.board["readme"] and "| Doing |" in fake.board["readme"]
              and "{" not in fake.board["readme"] and "| Ready |" not in fake.board["readme"])
        text = HERE.with_name(standard["readme"]["file"]).read_text(encoding="utf-8").format_map(plain)
        check("board-readme.md renders and names every standard view and column",
              "{" not in text and all(v["name"] in text for v in standard["views"])
              and all(plain[c["key"]] in text for c in standard["columns"]))

        # a view a person made is never taken for one of ours, and no number of runs piles views up
        fake = made(bent(lambda b: without(b, "Delivered")))
        fake.board["views"]["nodes"].append(fake.view_node(99, "Delivered (unfinished)", "TABLE_LAYOUT", "label:mine",
                                                           ["Title", "Labels"]))
        fake.board["views"]["totalCount"] += 1
        c1, t1, c2, t2 = both(fake)
        mine = next(v for v in fake.board["views"]["nodes"] if v["number"] == 99)
        check("a person's view named 'Delivered (unfinished)' is kept, and Delivered is created beside it",
              c2 == 0 and mine["name"] == "Delivered (unfinished)" and mine["filter"] == "label:mine"
              and 'create the view "Delivered"' in t1 and 'change the view "Delivered (unfinished)"' not in t1)

        def copies(fake, name):
            return sum(v["name"] == name for v in fake.board["views"]["nodes"])

        def three_runs(fake):
            for _ in range(3):
                both(fake)

        for label, spoil in [("a visible field less", lambda b: b["visible_fields"].pop()),
                             ("another filter", lambda b: b.update(filter="is:open"))]:
            fake = made(bent(lambda b: without(b, "Up next")))
            real = fake.write

            def spoiled(path, body, real=real, spoil=spoil):
                if path != "graphql":
                    body = copy.deepcopy(body)
                    spoil(body)
                return real(path, body)
            fake.write = spoiled
            three_runs(fake)
            check(f"GitHub creating the view with {label}: three runs never make more than two",
                  copies(fake, "Up next") <= 2)
        fake = made(bent(lambda b: view_of(b, "Backlog").update(filter="label:mine")))
        both(fake)
        for view in fake.board["views"]["nodes"]:
            if view["name"] == "Backlog":
                view["sortByFields"] = {"totalCount": 0, "nodes": []}
        three_runs(fake)
        check("the person's Backlog and ours with an order that lags: no third one", copies(fake, "Backlog") == 2)
        fake = made(bent(lambda b: view_of(b, "Backlog")["fields"]["nodes"].pop(3)))
        fake.board["views"]["nodes"][0]["fields"]["totalCount"] -= 1
        code, said = go(fake)
        check("a standard view that only hides a field goes to the screen, not to a second view",
              code == 0 and "view Backlog differs in visible fields" in said and "changes:" not in said)

        stage = {**plain, "status": "Stage", "priority": "Rank"}
        board = build(standard, stage)
        github_default(board, "Backlog", "Priority board", "Team items")
        for view in board["views"]["nodes"]:
            for part in ("fields", "groupByFields", "verticalGroupByFields"):
                for node in view[part]["nodes"]:
                    node["name"] = {"Status": "Stage", "Priority": "Rank"}.get(node["name"], node["name"])
            for node in view["sortByFields"]["nodes"]:
                node["field"] = {"name": {"Priority": "Rank"}.get(node["field"]["name"], node["field"]["name"])}
        c1, t1, c2, t2 = both(made(board), extra="fields:\n  status: Stage\n  priority: Rank\n")
        check("with the fields renamed, GitHub's original views are adjusted, not doubled",
              c2 == 0 and 'change the view "Backlog"' in t1 and 'into "Delivered"' in t1
              and 'create the view "Backlog"' not in t1)

        fake = made(bent(lambda b: without(b, "Up next")))
        next(f for f in fake.board["fields"]["nodes"] if f["name"] == "Parent issue").pop("databaseId")
        c1, t1, c2, t2 = both(fake)
        check("a field GitHub shows without its number is refused, with no traceback", c2 == 4 and "refused: 1" in t2)
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.after_write = lambda g: (g.cards.pop("C1", None), setattr(g, "read_down_after", g.writes))
        c1, t1, c2, t2 = both(fake)
        check("a lost card is reported even when the board cannot be read back",
              c2 == 4 and "acme/app#1 is gone" in t2 and "could not be read back" in t2)

        def off(board):
            without(board, "Up next")
            for flow in board["workflows"]["nodes"][:3]:
                flow["enabled"] = False
        c1, t1, c2, t2 = both(made(bent(off)))
        check("with automations left for the screen, the last line says the board is still out of the standard",
              c2 == 0 and "still out of the standard: 3 broken" in t2.splitlines()[-1])
        fake = made(bent(lambda b: without(b, "Up next")))
        c1, t1 = go(fake)
        fake.before_read = lambda g: g.reads > 2 and g.board.update(readme="written meanwhile, by someone")
        fake.reads = 0
        c2, t2 = go(fake, approve=code_in(t1))
        check("a board that changes while its cards are read gets no write", c2 == 1 and fake.writes == 0
              and "changed while its cards were read" in t2)

        # Delivered: created through "(unfinished)", finished on the next run
        fake = made(bent(lambda b: without(b, "Delivered")))
        fake.down_at = 2
        c1, t1, c2, t2 = both(fake)
        first = fake.requests[0]
        check("Delivered is created by REST without Closed, as (unfinished), then finished by the mutation",
              first[1]["name"] == "Delivered (unfinished)" and "visible_fields" in first[1]
              and "Closed" not in str([f for f in first[1]["visible_fields"]])
              and 'create the view "Delivered"' in t1 and "(unfinished)" in t1)
        check("gh dying between the two calls: exit 4, the change is named as not known, and the half view is left",
              c2 == 4 and "not known if it was done: create the view \"Delivered\"" in t2
              and "Delivered (unfinished)" in {v["name"] for v in fake.board["views"]["nodes"]})
        fake.down_at = None
        c1, t1, c2, t2 = both(fake)
        names_now = {v["name"] for v in fake.board["views"]["nodes"]}
        check("the next run adjusts the (unfinished) view into Delivered, with Closed; only its order is left",
              'change the view "Delivered (unfinished)"' in t1 and c2 == 0 and "Delivered" in names_now
              and "Delivered (unfinished)" not in names_now and order_only(fake))

        fake = made(bent(lambda b: without(b, "Delivered")))
        fake.down_at = 2
        both(fake)
        fake.down_at = None
        next(v for v in fake.board["views"]["nodes"] if v["name"] == "Delivered (unfinished)")["filter"] = "status:Done"
        c1, t1, c2, t2 = both(fake)
        check("an (unfinished) Delivered of the previous standard is finished with the new filter, with none beside it",
              c2 == 0 and order_only(fake) and [v["filter"] for v in delivered(fake)] == ["status:Done reason:completed"]
              and "Delivered (unfinished)" not in {v["name"] for v in fake.board["views"]["nodes"]})

        # a refusal does not stop the others; a fall does
        fake = made(bent(lambda b: (without(b, "Up next", "Delivered"), empty_text(b))))
        fake.refuse = ['"Up next"']
        c1, t1, c2, t2 = both(fake)
        check("a refused view: the others go on, exit 4, and the refused one goes to the screen by hand",
              c2 == 4 and "refused: 1" in t2 and "GitHub refused: create the view \"Up next\"" in t2
              and "Delivered" in {v["name"] for v in fake.board["views"]["nodes"]}
              and fake.board["readme"] != "" and "cards compared: 3" in t2)
        fake = made(bent(lambda b: (without(b, "Up next", "Delivered"), empty_text(b))))
        fake.down_at = 2
        c1, t1, c2, t2 = both(fake)
        check("gh down at the second write: done, not known, not done; exit 4; no card compared",
              c2 == 4 and 'done: the view "Up next" is created' in t2
              and 'not known if it was done: create the view "Delivered"' in t2
              and "not done: write the description" in t2
              and "not done: write the README" in t2 and "cards compared" not in t2)
        fake = made(bent(lambda b: without(b, "Delivered")))
        fake.board["fields"]["nodes"] = [f for f in fake.board["fields"]["nodes"] if f["name"] != "Closed"]
        fake.board["fields"]["totalCount"] = len(fake.board["fields"]["nodes"])
        c1, t1, c2, t2 = both(fake)
        check("a view that needs a field the board lacks is refused without calling GitHub",
              c2 == 4 and fake.writes == 0 and "the board has no field Closed" in t2)

        # nothing is written when the safety net fails
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.cards_down = True
        c1, t1, c2, t2 = both(fake)
        check("cards that cannot be read: nothing is written, exit 3", c2 == 3 and fake.writes == 0)
        fake = made(bent(lambda b: without(b, "Up next")))
        c1, t1 = go(fake)
        c2, t2 = go(fake, approve=code_in(t1), state=blocker / "state")
        check("a copy that cannot be saved: nothing is written, exit 3, and it says so",
              c2 == 3 and fake.writes == 0 and "the copy could not be saved" in t2)
        fake = made(bent(lambda b: (without(b, "Up next"), b.update(viewerCanUpdate=False))))
        c1, t1, c2, t2 = both(fake)
        check("a token that cannot update the board: the list, then 'not applied', exit 3, no write",
              c1 == 3 and c2 == 3 and fake.writes == 0 and "create the view" in t1
              and "this token cannot change the board" in t1)
        fake = made(bent(lambda b: b.update(viewerCanUpdate=False)))
        check("a token that cannot update, with nothing to change, is not an error", go(fake)[0] == 0)
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.read_down_after = 0
        check("a board that cannot be read is not checked, exit 3", go(fake)[0] == 3 and fake.writes == 0)
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.read_down_after = 1
        c1, t1, c2, t2 = both(fake)
        check("a board that cannot be read back after the writes says so, exit 4",
              c2 == 4 and "the result could not be read back" in t2)

        # the cards are compared after the writes
        def lose_card(g):
            g.cards.pop("C2", None)
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.after_write = lose_card
        c1, t1, c2, t2 = both(fake)
        check("a card that is gone is reported, exit 4, noting someone else may have changed it",
              c2 == 4 and "is gone" in t2 and "someone else may have changed them" in t2)
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.after_write = lambda g: g.cards["C1"]["values"].update(Status="Done")
        c1, t1, c2, t2 = both(fake)
        check("a value that changed is reported", c2 == 4 and "Status was 'Ready' and is 'Done'" in t2)
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.after_write = lambda g: g.cards["C1"]["values"].pop("Estimate")
        c1, t1, c2, t2 = both(fake)
        check("a value that disappeared is reported", c2 == 4 and "Estimate was 3 and is gone" in t2)

        def new_things(g):
            g.cards["NEW"] = {"title": "added", "values": {"Status": "Backlog"}}
            g.cards["C1"]["values"]["Priority"] = "High"
        fake = made(bent(lambda b: without(b, "Up next")))
        fake.after_write = new_things
        c1, t1, c2, t2 = both(fake)
        check("a new card and a value in a field that is new are not differences", c2 == 0 and "difference" not in t2)

        # usage and the off key
        lines = []
        code = run_check(None, root, None, lines.append, approve="abcd1234")
        check("--approve without --apply is a usage error", code == 2 and "--approve" in "".join(lines))
        fake = made(bent(lambda b: without(b, "Up next")))
        c, t = go(fake, extra="board_standard: off\n")
        check("board_standard: off with --apply is not checked, and nothing is asked of GitHub",
              c == 3 and "turned off in the configuration" in t and fake.reads == 0 and fake.writes == 0)
        c, t = go(fake, arg="acme/1", extra="board_standard: off\n")
        check("the off key is ignored with --board, with --apply too", c == 1 and "create the view" in t)

        # classification of what gh answers
        samples = [
            ("a graphql refusal", 1, '{"data":{"updateProjectV2View":null},"errors":[{"type":"NOT_FOUND","path":["x"],'
             '"message":"Could not resolve to a node with the global id of \'PVTV_x\'"}]}',
             "gh: Could not resolve", Refused),
            ("the rate limit", 1, '{"errors":[{"type":"RATE_LIMIT","code":"graphql_rate_limit",'
             '"message":"API rate limit already exceeded for user ID 1."}]}', "gh: API rate limit", BoardError),
            ("a secondary rate limit", 1, '{"message":"You have exceeded a secondary rate limit","status":"403"}',
             "gh: You have exceeded a secondary rate limit (HTTP 403)", BoardError),
            ("a REST 400", 1, '{"message":"Field validation errors","errors":{"unsupported_ids":[460127201]},'
             '"documentation_url":"x","status":"400"}', "gh: Field validation errors (HTTP 400)", Refused),
            ("a 502", 1, "<html>Bad gateway</html>", "gh: Bad Gateway (HTTP 502)", BoardError),
            ("a 401", 1, '{"message":"Bad credentials","status":"401"}', "gh: Bad credentials (HTTP 401)", BoardError),
            ("an answer that is not JSON", 0, "oops", "", BoardError),
            ("a failure with nothing to read", 1, "", "gh: something", BoardError)]
        for label, rc, out, err, expected in samples:
            try:
                classify(rc, out, err)
                got = None
            except (Refused, BoardError) as error:
                got = type(error)
            check(f"gh answering {label} is {expected.__name__}", got is expected)
        try:
            classify(1, samples[3][2], "")
        except Refused as error:
            check("a REST refusal carries the detail of what was refused", "unsupported_ids" in str(error))
        check("a good answer that merely mentions abuse and rate limit in a README is still an answer",
              classify(0, '{"data":{"x":{"readme":"abuse and rate limit"}}}', "")["data"]["x"]["readme"][:5] == "abuse")
        check("every query and mutation closes the braces and parentheses it opens",
              all(q.count("{") == q.count("}") and q.count("(") == q.count(")")
                  for q in (QUERY, ORG_QUERY, CARDS_QUERY, WORK_QUERY, *MUTATIONS.values())))
        check("no request ever carried a delete, nor updateProjectV2Field", not any(f.forbidden for f in fakes))
        check("every write went through POST bodies of graphql or views",
              all(path == "graphql" or path.endswith("/views") for f in fakes for path, _ in f.requests))

        check("a missing move-card.py is not checked and names execute-backlog, with no traceback",
              _missing_mover())
    print()
    if failed:
        print("selftest FAILED: " + "; ".join(failed))
        return 1
    print(f"selftest OK: {count} decisions")
    return 0


def _missing_mover() -> bool:
    """Run the check with move-card.py pointing nowhere."""
    global _mover, MOVER_PATH
    kept = _mover, MOVER_PATH
    _mover, MOVER_PATH = None, Path("/nonexistent/move-card.py")
    try:
        lines = []
        code = run_check("acme/1", Path.cwd(), say=lines.append)
        return code == NOT_CHECKED and "execute-backlog" in "\n".join(lines) and "Traceback" not in "\n".join(lines)
    finally:
        _mover, MOVER_PATH = kept


def main() -> int:
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    parser = argparse.ArgumentParser(description="Compare a GitHub Project board with the backlog board standard.")
    parser.add_argument("--board", metavar="OWNER/NUMBER", help="check this board instead of the configured one")
    parser.add_argument("--apply", action="store_true", help="correct what the API can: list first, then --approve")
    parser.add_argument("--approve", metavar="CODE", help="the code the list showed; needs --apply")
    args = parser.parse_args()
    return run_check(args.board, Path.cwd(), apply=args.apply, approve=args.approve)


if __name__ == "__main__":
    sys.exit(main())
