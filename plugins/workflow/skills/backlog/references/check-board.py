#!/usr/bin/env python3
"""Compare a GitHub Project board with the backlog board standard, and say what differs.

    python3 check-board.py [--board OWNER/NUMBER]
    python3 check-board.py --selftest

Without `--board` the board is the one in the `backlog` skill's config (schema:
skills/backlog/references/backlog-config.md), found as move-card.py finds it. With `--board` that board
is checked; the config's column and field names apply only when a config loads and names the same board,
and a missing or broken config is not an error. The standard is data: board-standard.json, beside this file.

Each deviation has a level. `broken`: a column, field or automation the skills or the automatic moves
depend on is missing or off. `different`: it only affects reading (a view, the description, the README,
the order of the columns, an extra column, the Size options). Extras the standard does not ask for (views,
fields, automations, visible fields) are never a deviation. Column and field names renamed in the config
are respected, inside the filters of the views too.

The report ends with a fixed "check by eye" list: what the API cannot show is never approved.

EXIT STATUS
    0  in the standard
    1  out of the standard (the report lists each deviation)
    2  wrong usage, including a malformed --board
    3  not checked: no config, `board_standard: off`, no network, board not found, an answer cut by
       pagination, the standard file or move-card.py missing. Nothing is claimed about the board.

WHAT IT DOES NOT COVER
    - What the API does not return (see the "check by eye" list printed in every report).
    - The sort and grouping of a view can lag behind a change made on the screen; those deviations say so.
    - A board with more than 50 fields, views or automations is not checked, never approved from a part.
    - The config reader is move-card.py's: the subset of YAML the schema uses.

It writes nothing to GitHub. `--selftest` runs without network.
"""

import argparse
import copy
import importlib.util
import json
import re
import sys
import tempfile
from pathlib import Path

IN_STANDARD, OUT, USAGE, NOT_CHECKED = 0, 1, 2, 3
HERE = Path(__file__).resolve()
STANDARD_PATH = HERE.with_name("board-standard.json")
MOVER_PATH = HERE.parents[2] / "execute-backlog" / "references" / "move-card.py"
LAG = "the API may lag behind a change made on the screen"

QUERY = """query($owner:String!,$number:Int!){
repositoryOwner(login:$owner){... on ProjectV2Owner{projectV2(number:$number){
url title shortDescription readme
fields(first:50){totalCount nodes{__typename ... on ProjectV2FieldCommon{name dataType}
 ... on ProjectV2SingleSelectField{options{name}}}}
views(first:50){totalCount nodes{name layout filter
 fields(first:50){totalCount nodes{... on ProjectV2FieldCommon{name}}}
 sortByFields(first:10){totalCount nodes{direction field{... on ProjectV2FieldCommon{name}}}}
 groupByFields(first:10){totalCount nodes{... on ProjectV2FieldCommon{name}}}
 verticalGroupByFields(first:10){totalCount nodes{... on ProjectV2FieldCommon{name}}}}}
workflows(first:50){totalCount nodes{name enabled}}
}}}}"""

_mover = None


class BoardError(Exception):
    """The board was not checked. Never a verdict about the board."""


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


def audit(standard: dict, names: dict, board: dict) -> list:
    """Deviations as (level, what, expected, found, causes): broken first, then different."""
    broken, different = [], []
    fields = {n["name"].casefold(): n for n in nodes_of(board.get("fields")) if n.get("name")}

    status_ok = False
    for spec in standard["fields"]:
        name = names[spec["key"]]
        node = fields.get(name.casefold())
        expected = f'a {spec["type"]} field named {name}'
        if not node:
            broken.append(("broken", f"field {name} missing", expected, "no such field", spec["causes"]))
            continue
        if node.get("dataType") != spec["type"]:
            broken.append(("broken", f"field {name} has another type", expected,
                           f'a {node.get("dataType")} field', spec["causes"]))
            continue
        found = [o["name"] for o in node.get("options") or []]
        if spec["key"] == "status":
            status_ok = True
            columns = found
        elif "options" in spec and [o.casefold() for o in found] != [o.casefold() for o in spec["options"]]:
            different.append(("different", f"field {name} has other options", ", ".join(spec["options"]),
                              ", ".join(found) or "none", spec["options_causes"]))

    if status_ok:
        have = {c.casefold() for c in columns}
        wanted = standard["columns"]
        for column in wanted:
            if names[column["key"]].casefold() not in have:
                broken.append(("broken", f'column {names[column["key"]]} missing',
                               f'a {names["status"]} option named {names[column["key"]]}',
                               "options: " + ", ".join(columns), column["causes"]))
        expected_names = {names[c["key"]].casefold() for c in wanted}
        for extra in (c for c in columns if c.casefold() not in expected_names):
            different.append(("different", f"extra column {extra}", "only the standard columns",
                              f"a column named {extra}", standard["column_rules"]["extra"]))
        order = [names[c["key"]] for c in wanted if names[c["key"]].casefold() in have]
        seen = [c for c in columns if c.casefold() in expected_names]
        if [c.casefold() for c in seen] != [c.casefold() for c in order]:
            different.append(("different", "columns out of order", ", ".join(order), ", ".join(seen),
                              standard["column_rules"]["order"]))

    views = {n["name"].casefold(): n for n in nodes_of(board.get("views")) if n.get("name")}
    for spec in standard["views"]:
        node = views.get(spec["name"].casefold())
        if not node:
            different.append(("different", f'view {spec["name"]} missing', f'a view named {spec["name"]}',
                              "no such view", spec["causes"]))
            continue
        gaps = view_differences(spec, node, names, standard["visible"])
        if gaps:
            causes = [spec["filter_causes"] if a == "filter" else standard["view_rules"][a] for a, _, _ in gaps]
            lag = any(a in ("sort", "grouping", "columns by") for a, _, _ in gaps)
            different.append(("different", f'view {spec["name"]} differs in ' + ", ".join(a for a, _, _ in gaps),
                              "; ".join(f"{a}: {e}" for a, e, _ in gaps),
                              "; ".join(f"{a}: {f}" for a, _, f in gaps),
                              "; ".join(dict.fromkeys(causes)) + (f" ({LAG})" if lag else "")))

    enabled = {n["name"].casefold(): n.get("enabled") for n in nodes_of(board.get("workflows")) if n.get("name")}
    for spec in standard["automations"]:
        state = enabled.get(spec["name"].casefold())
        if state is not True:
            broken.append(("broken", f'automation {spec["name"]} ' + ("is off" if state is False else "is absent"),
                           "enabled", "off" if state is False else "absent", spec["causes"]))

    for key, label in (("shortDescription", "description"), ("readme", "README")):
        if not (board.get(key) or "").strip():
            different.append(("different", f"the board has no {label}", f"a {label} that is not empty",
                              "empty", standard["description" if key == "shortDescription" else "readme"]["causes"]))
    return broken + different


def report(board: dict, where: str, deviations: list, standard: dict, names: dict, say) -> int:
    head = f'{where} "{board.get("title")}" ({board.get("url")}): '
    if not deviations:
        say(head + "in the standard")
    else:
        broken = sum(d[0] == "broken" for d in deviations)
        say(head + f"out of the standard: {broken} broken, {len(deviations) - broken} different")
        for level, what, expected, found, causes in deviations:
            say(f"{level}: {what}\n    expected: {expected}\n    found: {found}\n    causes: {causes}")
    say("check by eye (the API cannot show these):")
    for item in standard["eye"]:
        say("  - " + item.format_map(names))
    return OUT if deviations else IN_STANDARD


# ── run ───────────────────────────────────────────────────────────────────

def run_check(board_arg: "str | None", start: Path, run=None, say=print) -> int:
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
        try:
            data = (run or mover().graphql)(QUERY, {"owner": str(owner), "number": int(number)})
        except mover().BoardError as error:
            raise BoardError(f"board {where} could not be read: {error}") from None
        if not (data or {}).get("repositoryOwner"):
            raise BoardError(f"owner {owner} not found or not visible")
        board = (data["repositoryOwner"] or {}).get("projectV2")
        if not board:
            raise BoardError(f"board {where} not found or not visible to this token")
        deviations = audit(standard, names, board)
    except BoardError as error:
        say(f"not checked: {error}")
        return NOT_CHECKED
    return report(board, where, deviations, standard, names, say)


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

    return {"url": "https://github.com/orgs/acme/projects/1", "title": "ACME", "shortDescription": "A board.",
            "readme": "# Read me",
            "fields": conn([field(s) for s in standard["fields"]] + [{"name": "Labels", "dataType": "LABELS"}]),
            "views": conn([view(s) for s in standard["views"]] + [{**view(standard["views"][0]), "name": "Mine"}]),
            "workflows": conn([{"name": a["name"], "enabled": True} for a in standard["automations"]]
                              + [{"name": "Extra flow", "enabled": False}])}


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

        def __init__(self, board=None, owner=True, down=False):
            self.board, self.owner, self.down, self.queries = board, owner, down, 0

        def __call__(self, query, variables):
            self.queries += 1
            if self.down:
                raise move.BoardError("gh did not answer")
            return {"repositoryOwner": {"projectV2": self.board} if self.owner else None}

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve() / "app"
        (root / ".git").mkdir(parents=True)
        (root / ".github").mkdir()
        config = root / ".github" / "backlog.yml"
        base = "version: 1\nrepo: acme/app\nproject:\n  owner: acme\n  number: 1\n"

        def attempt(board, arg=None, extra="", start=root, write=True, **flags):
            if write:
                config.write_text(base + extra, encoding="utf-8")
            lines, fake = [], Fake(board, **flags)
            code = run_check(arg, start, fake, lines.append)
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
        code, said, _ = attempt(bent(lambda b: view_of(b, "Backlog")["groupByFields"]["nodes"].append({"name": "Size"})))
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
        check("Delivered grouped by Status passes (the API cannot show it)", code == 0)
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
        check("the off key is ignored with --board", code == 0 and fake.queries == 1)
        code, said, fake = attempt(build(standard, plain), extra="board_standard: on\n")
        check("any other value of the key checks", code == 0)

        for bad in ("acme", "acme/x", "acme/1/2", "/3", ""):
            code, said, fake = attempt(build(standard, plain), arg=bad)
            check(f"malformed --board '{bad}' is a usage error", code == 2 and fake.queries == 0)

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
    args = parser.parse_args()
    return run_check(args.board, Path.cwd())


if __name__ == "__main__":
    sys.exit(main())
