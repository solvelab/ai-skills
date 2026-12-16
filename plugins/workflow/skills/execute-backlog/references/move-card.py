#!/usr/bin/env python3
"""Move an issue's GitHub Project card one column forward, and prove it moved.

    python3 move-card.py <issue> --to ready|in_progress|review|done
    python3 move-card.py <issue> --read

`<issue>` is a number, `owner/repo#n` or an issue URL. The board, the column names and the mirrors come
from the `backlog` skill's config (schema: skills/backlog/references/backlog-config.md): inside a
repository its `.github/backlog.yml`, else the `backlog.yml` beside the repository; at a workspace root,
the `backlog.yml` there. A bare number is resolved against `workspace.issues_repo`, then `repo`, then
the repository's `origin` remote.

The card walks Backlog -> Ready -> In progress -> In review -> Done. The script refuses a move that skips a
column, naming the one that comes next, and a move backwards. After writing, it reads the status back
and reports what the board says. A column the board does not have leaves the sequence.

EXIT STATUS
    0  the card is in the requested column (moved now, or already there)
    1  refused: the move skips a column or goes back. Nothing was written
    2  wrong usage
    3  not determined: no config, network, card or Status field. Nothing is claimed about the board.
       Report it and carry on: board sync never fails an execution

One GraphQL query from the issue answers item, project, field, options and current status, so no id is
ever stored and `gh project item-list`, which lags right after `item-add`, is not used.

BLOCKERS: after a successful move (or "already there") to ready or in_progress, a second, separate query
reads the issue's native blockers and prints one `warning: blocked by <url> "<title>"` per OPEN one. It is
only a warning: the exit status never changes. If the query fails, or an open blocker cannot be seen or is
beyond the first 50, the output says the blockers were not (fully) read, never that there are none. GitHub
leaves a blocker the account cannot see out of the list and of its total; only the dependency summary
counts it, so the comparison is with the summary. It stays out of the card query so a server without the
field cannot break a move or the hook.

READ: `--read` moves nothing. It is step 2 of the skill as one call: one GraphQL query for the item's links and
assignees and one `gh api user`, answered as one JSON object with the keys `open_blockers`, `hidden_blockers`,
`parent`, `parts`, `assignees` and `login`. A reading that failed is `null` and named in `not_read`, never an
empty list or zero. It returns facts only; what to do with them is the skill's step 3. Exit 0 whenever it
printed the object, 3 when the issue could not even be resolved.

`claude/global/hooks/board-rite.py` imports this file for `read_card`, so the sequence has one home.

WHAT IT DOES NOT COVER
    - It never adds the issue to a board (that is `gh project item-add`). It moves to Done only a closed
      issue, and only from In review: the skill does it in its closing check after the merge.
    - The config reader understands the subset the schema uses (indented maps, scalars, lists of maps,
      `[a, b]`), not YAML: anchors, block scalars and tabs are not read.
    - An issue on more than 20 Projects is read only up to the twentieth.
    - A mirror (`extra_projects`) is only ever moved forward, and its failure is a warning.
    - Blockers are not read for `--to review`, a refusal or an undetermined outcome, and they never
      stop or undo a move: stopping is the skill's job.

Persists nothing; credentials stay inside `gh`. `--selftest` runs without network.
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

OK, REFUSED, UNDETERMINED = 0, 1, 3
GH_TIMEOUT = 7                         # seconds; below the timeout the hook's wiring gives it
TARGETS = ("ready", "in_progress", "review", "done")
DEFAULT_COLUMNS = {"ready": "Ready", "in_progress": "In progress", "review": "In review"}
FIXED_DONE = "Done"  # lean: fixed name "Done" -> read columns.done when a board names it otherwise

QUERY = """query($owner:String!,$repo:String!,$number:Int!,$field:String!){
repository(owner:$owner,name:$repo){issue(number:$number){number url title state
projectItems(first:20){nodes{id project{id number owner{... on Organization{login} ... on User{login}}
field(name:$field){... on ProjectV2SingleSelectField{id options{id name}}}}
fieldValueByName(name:$field){... on ProjectV2ItemFieldSingleSelectValue{name}}}}}}}"""

MUTATION = """mutation($project:ID!,$item:ID!,$field:ID!,$option:String!){
updateProjectV2ItemFieldValue(input:{projectId:$project,itemId:$item,fieldId:$field,
value:{singleSelectOptionId:$option}}){projectV2Item{id}}}"""

BLOCKERS_QUERY = """query($owner:String!,$repo:String!,$number:Int!){
repository(owner:$owner,name:$repo){issue(number:$number){issueDependenciesSummary{blockedBy}
blockedBy(first:50){nodes{number title state url}}}}}"""

READ_QUERY = """query($owner:String!,$repo:String!,$number:Int!){
repository(owner:$owner,name:$repo){issue(number:$number){parent{url} subIssuesSummary{total}
issueDependenciesSummary{blockedBy} blockedBy(first:50){nodes{title url state}}
assignees(first:20){nodes{login}}}}}"""


class BoardError(Exception):
    """The board could not be read or written. Never a verdict about the card."""


# ── config ────────────────────────────────────────────────────────────────

def scalar(text: str):
    text = text.strip()
    if text[:1] in "\"'" and text[:1]:
        end = text.find(text[0], 1)
        return text[1:end] if end > 0 else text[1:]
    text = re.split(r"(?:^|\s)#", text, maxsplit=1)[0].strip()
    if text.startswith("[") and text.endswith("]"):
        return [scalar(part) for part in text[1:-1].split(",") if part.strip()]
    return int(text) if re.fullmatch(r"\d+", text) else text


def parse_config(text: str) -> dict:
    """The subset of YAML the backlog config uses, as nested dicts and lists."""
    # lean: subset reader, stdlib only -> PyYAML when the schema needs a construct this cannot read
    rows = []
    for raw in text.splitlines():
        body = raw.lstrip(" ")
        if body.strip() and not body.startswith(("#", "---")):
            indent = len(raw) - len(body)
            if body.startswith("- "):
                rows.append((indent, "-"))
                inner = body[2:].lstrip(" ")
                indent, body = indent + len(body) - len(inner), inner
            rows.append((indent, body.rstrip()))

    def block(at: int, indent: int):
        if rows[at][1] == "-":
            items = []
            while at < len(rows) and rows[at] == (indent, "-"):
                if re.match(r"[\w.-]+:(\s|$)", rows[at + 1][1]):
                    value, at = block(at + 1, rows[at + 1][0])
                else:
                    value, at = scalar(rows[at + 1][1]), at + 2
                items.append(value)
            return items, at
        found = {}
        while at < len(rows) and rows[at][0] == indent and rows[at][1] != "-":
            key, _, rest = rows[at][1].partition(":")
            value, at = scalar(rest) if rest.strip() else None, at + 1
            if value in (None, "") and at < len(rows) and (
                    rows[at][0] > indent or rows[at] == (indent, "-")):
                value, at = block(at, rows[at][0])
            found[key.strip()] = value
        return found, at

    if not rows:
        return {}
    try:
        value, end = block(0, rows[0][0])
    except (IndexError, RecursionError):
        raise BoardError("the backlog config could not be read") from None
    if end != len(rows) or not isinstance(value, dict):
        raise BoardError("the backlog config could not be read")
    return value


def section(config: dict, key: str) -> dict:
    value = config.get(key)
    return value if isinstance(value, dict) else {}


def repo_root(start: Path) -> "Path | None":
    start = start.resolve()
    return next((p for p in (start, *start.parents) if (p / ".git").exists()), None)


def load_config(start: Path) -> dict:
    """File by file, the precedence backlog-config.md states."""
    root = repo_root(start)
    candidates = ([root / ".github/backlog.yml", root.parent / "backlog.yml"] if root
                  else [start / "backlog.yml"])
    for path in candidates:
        if path.is_file():
            try:
                config = parse_config(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError) as error:
                raise BoardError(f"cannot read {path}: {error}") from None
            project = section(config, "project")
            if not project.get("owner") or not isinstance(project.get("number"), int):
                raise BoardError(f"{path} names no project.owner and project.number")
            return config
    raise BoardError("no backlog config found (" + " or ".join(str(p) for p in candidates) + ")")


def resolve_issue(issue: str, config: dict, start: Path) -> "tuple[str, str, int]":
    """(owner, repo, number) for a URL, `owner/repo#n`, or a bare number."""
    full = re.fullmatch(r"(?:https?://[^/]+/)?([\w.-]+)/([\w.-]+)(?:/issues/|#)(\d+)/?", issue)
    if full:
        return full[1], full[2], int(full[3])
    bare = re.fullmatch(r"#?(\d+)", issue)
    if not bare:
        raise BoardError(f"'{issue}' is not an issue number, owner/repo#n or an issue URL")
    home = section(config, "workspace").get("issues_repo") or config.get("repo")
    if not home:
        try:
            done = subprocess.run(["git", "-C", str(start), "remote", "get-url", "origin"],
                                  capture_output=True, text=True, timeout=GH_TIMEOUT)
        except (OSError, subprocess.TimeoutExpired):
            raise BoardError("git could not name the origin remote") from None
        home = done.stdout.strip()
    named = re.search(r"([\w.-]+)/([\w.-]+?)(?:\.git)?/?$", str(home))
    if not named:
        raise BoardError("no repository to resolve the issue number against; pass the issue URL")
    return named[1], named[2], int(bare[1])


# ── board ─────────────────────────────────────────────────────────────────

def graphql(query: str, variables: dict) -> dict:
    args = ["gh", "api", "graphql", "-f", "query=" + query]
    for key, value in variables.items():
        args += ["-F" if isinstance(value, int) else "-f", f"{key}={value}"]
    try:
        done = subprocess.run(args, capture_output=True, text=True, timeout=GH_TIMEOUT)
    except FileNotFoundError:
        raise BoardError("gh is not installed") from None
    except subprocess.TimeoutExpired:
        raise BoardError(f"gh did not answer in {GH_TIMEOUT}s") from None
    try:
        data = json.loads(done.stdout).get("data")
    except (json.JSONDecodeError, AttributeError):
        data = None
    # gh exits non-zero when one Project of many is not visible, yet still prints the rest.
    if not data or (done.returncode and not any(data.values())):
        lines = done.stderr.strip().splitlines()
        raise BoardError(lines[0] if lines else "gh returned no data")
    return data


class Card:
    """One issue on one board: where it is, and the columns it walks."""

    def __init__(self, issue: dict, item: dict, config: dict, default: "str | None" = None):
        self.number, self.url = issue["number"], issue["url"]
        self.title, self.is_open = issue["title"], issue["state"] == "OPEN"
        project = item["project"]
        self.board = f"{project['owner']['login']}/{project['number']}"
        self.ids = {"project": project["id"], "item": item["id"]}
        field = project.get("field") or {}
        if not field.get("options"):
            raise BoardError(f"board {self.board} has no Status field with options")
        self.ids["field"] = field["id"]
        self.options = {o["name"].casefold(): (o["id"], o["name"]) for o in field["options"]}
        self.status = (item.get("fieldValueByName") or {}).get("name")
        names = {**DEFAULT_COLUMNS, **section(config, "columns")}
        first = default or section(config, "defaults").get("status") or "Backlog"
        walk = [("default", first), *((t, names[t]) for t in TARGETS if t != "done"),
                ("done", FIXED_DONE)]
        self.walk = [(key, self.options[str(name).casefold()][1]) for key, name in walk
                     if str(name).casefold() in self.options]

    def index(self, key: str) -> "int | None":
        return next((i for i, (k, _) in enumerate(self.walk) if k == key), None)

    @property
    def position(self) -> "int | None":
        """Index of the current column; a card with no status sits at the start; None if unknown."""
        if self.status is None:
            return 0 if self.index("default") is not None else -1
        return next((i for i, (_, name) in enumerate(self.walk) if name == self.status), None)


def items_of(issue: dict) -> dict:
    """(owner, number) -> item, for every Project of the issue this token can see."""
    found = {}
    for item in (issue.get("projectItems") or {}).get("nodes") or []:
        project = (item or {}).get("project")
        if project and project.get("owner"):
            found[(project["owner"]["login"].casefold(), project["number"])] = item
    return found


def fetch_issue(ref: "tuple[str, str, int]", config: dict, run=graphql) -> dict:
    owner, repo, number = ref
    field = section(config, "fields").get("status") or "Status"
    data = run(QUERY, {"owner": owner, "repo": repo, "number": number, "field": field})
    issue = (data.get("repository") or {}).get("issue")
    if not issue:
        raise BoardError(f"issue {owner}/{repo}#{number} not found")
    return issue


def primary_card(issue: dict, config: dict) -> Card:
    project = config["project"]
    item = items_of(issue).get((str(project["owner"]).casefold(), project["number"]))
    if not item:
        raise BoardError(f"{issue['url']} is not on board {project['owner']}/{project['number']}; add it: "
                         f"gh project item-add {project['number']} --owner {project['owner']} "
                         f"--url {issue['url']}")
    return Card(issue, item, config)


def read_card(issue: str, start: Path, run=graphql) -> Card:
    """The card of `issue` on the configured board. Raises BoardError when it cannot be read."""
    config = load_config(start)
    return primary_card(fetch_issue(resolve_issue(issue, config, start), config, run), config)


def decide(card: Card, target: str) -> "tuple[str, str]":
    """('stay' | 'move' | 'refuse', message) for moving this card to the target column."""
    goal, here = card.index(target), card.position
    if goal is None:
        raise BoardError(f"board {card.board} has no column for '{target}'")
    wanted = card.walk[goal][1]
    if target == "done" and card.is_open:
        return "refuse", (f"refused: issue #{card.number} is still open. "
                          "Done only follows a closed issue")
    if here is None:
        raise BoardError(f"the card is in '{card.status}', a column the config does not name")
    if here == goal:
        return "stay", f"already in '{wanted}'"
    current = card.status or "no status"
    if here > goal:
        return "refuse", (f"refused: the card is in '{current}', past '{wanted}'. "
                          "A card only goes back when the user asks")
    if goal - here > 1:
        key, name = card.walk[here + 1]
        return "refuse", (f"refused: '{current}' -> '{wanted}' skips '{name}'. "
                          f"Move it there first: --to {key}")
    return "move", f"'{current}' -> '{wanted}'"


def write(card: Card, target: str, run) -> None:
    option = card.options[card.walk[card.index(target)][1].casefold()][0]
    run(MUTATION, {**card.ids, "option": option})


def blocker_warnings(ref: "tuple[str, str, int]", run) -> "list[str]":
    """One warning per open native blocker; a failed or partial read says so, never 'none'."""
    owner, repo, number = ref
    try:
        data = run(BLOCKERS_QUERY, {"owner": owner, "repo": repo, "number": number})
        issue = (data.get("repository") or {}).get("issue") or {}
        blocked = issue.get("blockedBy")
        if not isinstance(blocked, dict):
            raise BoardError("the answer has no blockedBy field")
    except BoardError as error:
        return [f"warning: blockers not read: {error}"]
    nodes = blocked.get("nodes") or []
    lines = [f'warning: blocked by {n.get("url")} "{n.get("title")}"'
             for n in nodes if n and n.get("state") == "OPEN"]
    open_count = (issue.get("issueDependenciesSummary") or {}).get("blockedBy")
    if open_count is None:
        return lines + ["warning: blockers not fully read: the answer has no dependency summary"]
    hidden_blockers = open_count - len(lines)
    if hidden_blockers > 0:
        lines.append(f"warning: blockers not fully read: {hidden_blockers} open "
                     "not visible to this account or beyond the first 50")
    return lines


def whoami() -> str:
    """The login `gh` is authenticated as."""
    try:
        done = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True,
                              timeout=GH_TIMEOUT)
    except FileNotFoundError:
        raise BoardError("gh is not installed") from None
    except subprocess.TimeoutExpired:
        raise BoardError(f"gh did not answer in {GH_TIMEOUT}s") from None
    login = done.stdout.strip()
    if done.returncode or not login:
        raise BoardError((done.stderr.strip().splitlines() or ["gh returned no login"])[0])
    return login


def item_facts(ref: "tuple[str, str, int]", run=graphql, who=whoami) -> dict:
    """Step 2's reading as facts. A key that could not be read is None and listed in `not_read`."""
    owner, repo, number = ref
    facts = {"open_blockers": None, "hidden_blockers": None, "parent": None, "parts": None,
             "assignees": None, "login": None, "not_read": []}
    try:
        issue = (run(READ_QUERY, {"owner": owner, "repo": repo, "number": number}).get("repository")
                 or {}).get("issue")
        if not isinstance(issue, dict) or not isinstance(issue.get("blockedBy"), dict):
            raise BoardError("the answer has no issue links")
        opened = [{"title": n.get("title"), "url": n.get("url")}
                  for n in issue["blockedBy"].get("nodes") or [] if n and n.get("state") == "OPEN"]
        count = (issue.get("issueDependenciesSummary") or {}).get("blockedBy")
        facts["open_blockers"] = opened
        if count is None:
            facts["not_read"].append("hidden_blockers")
        else:
            facts["hidden_blockers"] = max(count - len(opened), 0)
        facts["parent"] = (issue.get("parent") or {}).get("url")
        facts["parts"] = (issue.get("subIssuesSummary") or {}).get("total", 0)
        nodes = (issue.get("assignees") or {}).get("nodes")
        if nodes is None:
            facts["not_read"].append("assignees")
        else:
            facts["assignees"] = [n["login"] for n in nodes if n]
    except BoardError as error:
        facts["not_read"] += [k for k in ("open_blockers", "hidden_blockers", "parent", "parts", "assignees")
                              if k not in facts["not_read"]]
        facts["error"] = str(error)
    try:
        facts["login"] = who()
    except BoardError as error:
        facts["not_read"].append("login")
        facts["error"] = "; ".join(filter(None, [facts.get("error"), str(error)]))
    return facts


def read(issue: str, start: Path, run=graphql, who=whoami, say=print) -> int:
    try:
        ref = resolve_issue(issue, load_config(start), start)
    except BoardError as error:
        say(f"not determined: {error}")
        return UNDETERMINED
    say(json.dumps(item_facts(ref, run, who), indent=2))
    return OK


def move(issue: str, target: str, start: Path, run=graphql, say=print) -> int:
    try:
        config = load_config(start)
        ref = resolve_issue(issue, config, start)
        fetched = fetch_issue(ref, config, run)
        card = primary_card(fetched, config)
        verdict, message = decide(card, target)
        label = f"#{card.number} on {card.board}"
        if verdict == "refuse":
            say(f"{label}: {message}")
            return REFUSED
        if verdict == "move":
            write(card, target, run)
        mirrors = config.get("extra_projects")
        mirrors = [m for m in mirrors if isinstance(m, dict)] if isinstance(mirrors, list) else []
        moved = []
        for mirror in mirrors:
            name = f"{mirror.get('owner')}/{mirror.get('number')}"
            try:
                item = items_of(fetched).get((str(mirror.get("owner")).casefold(), mirror.get("number")))
                if not item:
                    raise BoardError("the issue is not on it, or it is not visible")
                twin = Card(fetched, item, config, mirror.get("status"))
                goal, here = twin.index(target), twin.position
                if goal is None or here is None or here > goal:
                    raise BoardError(f"left in '{twin.status}'")
                if here < goal:
                    write(twin, target, run)
                moved.append(name)
            except BoardError as error:
                say(f"warning: mirror {name} skipped: {error}")
        if verdict == "move" or moved:
            after = primary_card(fetch_issue(ref, config, run), config)
            if after.position != after.index(target):
                raise BoardError(f"wrote '{target}' but the board reads '{after.status}'")
        say(f"{label}: {message} (read back)" if verdict == "move" else f"{label}: {message}")
        for name in moved:
            say(f"mirror {name}: synced")
        if target in ("ready", "in_progress"):
            for line in blocker_warnings(ref, run):
                say(line)
        return OK
    except BoardError as error:
        say(f"not determined: {error}")
        return UNDETERMINED


# ── selftest ──────────────────────────────────────────────────────────────

class FakeBoard:
    """Answers `graphql` from memory, so every decision is exercised without network."""

    def __init__(self, status="Backlog", columns=("Backlog", "Ready", "In progress", "In review", "Done"),
                 boards=(("acme", 1),), state="OPEN", stuck=False, down=False,
                 blockers=(), blockers_down=False, open_count=None):
        self.columns, self.state, self.stuck, self.down = columns, state, stuck, down
        self.blockers, self.blockers_down, self.blocker_queries = list(blockers), blockers_down, 0
        self.open_count = (sum(1 for b in self.blockers if b and b["state"] == "OPEN")
                           if open_count is None else open_count)
        self.status = {board: status for board in boards}
        self.writes = []

    def __call__(self, query, variables):
        if self.down:
            raise BoardError("gh did not answer")
        if query is BLOCKERS_QUERY:
            self.blocker_queries += 1
            if self.blockers_down:
                raise BoardError("gh did not answer")
            return {"repository": {"issue": {
                "issueDependenciesSummary": {"blockedBy": self.open_count},
                "blockedBy": {"nodes": self.blockers}}}}
        if query is MUTATION:
            board = next(b for b in self.status if f"P{b[1]}" == variables["project"])
            self.writes.append((board, variables["option"]))
            if not self.stuck:
                self.status[board] = variables["option"].removeprefix("o:")
            return {"updateProjectV2ItemFieldValue": {}}
        nodes = [{"id": f"I{number}",
                  "project": {"id": f"P{number}", "number": number, "owner": {"login": owner},
                              "field": {"id": "F", "options": [{"id": "o:" + c, "name": c}
                                                               for c in self.columns]}},
                  "fieldValueByName": {"name": status} if status else None}
                 for (owner, number), status in self.status.items()]
        return {"repository": {"issue": {
            "number": variables["number"], "title": "Sample", "state": self.state,
            "url": f"https://github.com/{variables['owner']}/{variables['repo']}/issues/{variables['number']}",
            "projectItems": {"nodes": nodes}}}}


def selftest() -> int:
    import tempfile
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    base = "version: 1\nrepo: acme/app\nproject:\n  owner: acme   # the org\n  number: 1\n"
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve() / "space" / "app"
        (root / ".git").mkdir(parents=True)
        (root / ".github").mkdir()
        (root / "src").mkdir()
        config = root / ".github" / "backlog.yml"
        config.write_text(base, encoding="utf-8")

        def attempt(board, target, issue="7", start=root):
            lines = []
            return move(issue, target, start, run=board, say=lines.append), "\n".join(lines)

        for status, target, code, wrote, text in [
                ("Backlog", "ready", OK, 1, "'Backlog' -> 'Ready' (read back)"),
                ("Ready", "in_progress", OK, 1, "'Ready' -> 'In progress'"),
                ("In progress", "review", OK, 1, "'In progress' -> 'In review'"),
                (None, "ready", OK, 1, "'no status' -> 'Ready'"),
                ("Ready", "ready", OK, 0, "already in 'Ready'"),
                ("Backlog", "in_progress", REFUSED, 0, "skips 'Ready'. Move it there first: --to ready"),
                ("Backlog", "review", REFUSED, 0, "skips 'Ready'"),
                ("Ready", "review", REFUSED, 0, "skips 'In progress'"),
                ("In review", "in_progress", REFUSED, 0, "past 'In progress'"),
                ("Done", "ready", REFUSED, 0, "past 'Ready'"),
        ]:
            board = FakeBoard(status)
            got, said = attempt(board, target)
            check(f"{status} -> {target}: exit {code}, {wrote} write(s)",
                  got == code and len(board.writes) == wrote and text in said)

        board = FakeBoard("Backlog", columns=("Backlog", "In progress", "Done"))
        check("a board without Ready goes straight to In progress", attempt(board, "in_progress")[0] == OK)
        check("a column the board lacks is not determined, never refused",
              attempt(FakeBoard(columns=("Backlog", "Done")), "ready")[0] == UNDETERMINED)
        check("a status the config does not name is not determined",
              attempt(FakeBoard("Blocked", columns=("Backlog", "Ready", "Blocked")), "ready")[0] == UNDETERMINED)
        check("a write the board does not show is not reported as moved",
              attempt(FakeBoard(stuck=True), "ready")[0] == UNDETERMINED)
        check("no network is not determined", attempt(FakeBoard(down=True), "ready")[0] == UNDETERMINED)
        code, said = attempt(FakeBoard(boards=(("other", 9),)), "ready")
        check("an issue off the board names the command that adds it",
              code == UNDETERMINED and "gh project item-add 1 --owner acme" in said)
        check("a subdirectory reads the repository's config",
              attempt(FakeBoard(), "ready", start=root / "src")[0] == OK)
        check("garbage in place of an issue is not determined",
              attempt(FakeBoard(), "ready", issue="seven")[0] == UNDETERMINED)

        def blocker(number, state):
            return {"number": number, "title": f"Dep {number}", "state": state,
                    "url": f"https://github.com/acme/app/issues/{number}"}

        board = FakeBoard(blockers=[blocker(3, "OPEN")])
        code, said = attempt(board, "ready")
        check("an open blocker is listed and the card is moved with exit 0",
              code == OK and len(board.writes) == 1
              and 'warning: blocked by https://github.com/acme/app/issues/3 "Dep 3"' in said
              and said.startswith("#7 on acme/1: 'Backlog' -> 'Ready' (read back)"))
        code, said = attempt(FakeBoard("Ready", blockers=[blocker(3, "OPEN")]), "in_progress")
        check("in_progress lists the open blocker too", code == OK and "blocked by" in said)
        code, said = attempt(FakeBoard("Ready", blockers=[blocker(3, "OPEN")]), "ready")
        check("a card already in the column still lists", code == OK and "already in 'Ready'" in said
              and "blocked by" in said)
        code, said = attempt(FakeBoard(blockers=[blocker(4, "CLOSED")]), "ready")
        check("a closed blocker is not listed", code == OK and "blocked by" not in said
              and "not read" not in said)
        code, said = attempt(FakeBoard(blockers=[blocker(3, "OPEN"), blocker(4, "CLOSED")]), "ready")
        check("one open and one closed list only the open one",
              code == OK and "issues/3" in said and "issues/4" not in said)
        code, said = attempt(FakeBoard(), "ready")
        check("no blocker adds no output", code == OK and said.count("\n") == 0)
        code, said = attempt(FakeBoard(blockers_down=True), "ready")
        check("a failed blocker query keeps exit 0 and says not read",
              code == OK and "warning: blockers not read: gh did not answer" in said)
        # GitHub drops a hidden blocker from the nodes AND from totalCount: only the summary counts it.
        for name, seen, open_count, hidden in [
                ("an open blocker that is not visible, with an empty list", [], 1, 1),
                ("an open blocker that is not visible, beside a visible closed one", [blocker(4, "CLOSED")], 1, 1),
                ("an open blocker that is not visible, beside a visible open one", [blocker(3, "OPEN")], 3, 2),
                ("an open blocker beyond the first 50", [blocker(4, "CLOSED")] * 50, 1, 1),
                ("an open blocker returned as a null node", [None, blocker(3, "OPEN")], 2, 1),
        ]:
            board = FakeBoard(blockers=seen, open_count=open_count)
            code, said = attempt(board, "ready")
            check(f"{name}: moved, exit 0, {hidden} not fully read",
                  code == OK and len(board.writes) == 1
                  and f"warning: blockers not fully read: {hidden} open " in said
                  and ("issues/3" in said) == (blocker(3, "OPEN") in seen) and "issues/4" not in said)
        for name, seen, open_count in [
                ("a closed blocker that is not visible", [], 0),
                ("a closed blocker returned as a null node", [None], 0),
                ("a summary that lags behind a visible open blocker", [blocker(3, "OPEN")], 0),
        ]:
            code, said = attempt(FakeBoard(blockers=seen, open_count=open_count), "ready")
            check(f"{name} is not reported as unread", code == OK and "not fully read" not in said
                  and said.count("blocked by") == len([b for b in seen if b]))

        check("an answer without the summary says not fully read, and still lists the visible one",
              [line.split(":")[1].split(" http")[0] for line in blocker_warnings(
                  ("acme", "app", 7), lambda q, v: {"repository": {"issue": {
                      "blockedBy": {"nodes": [blocker(3, "OPEN")]}}}})]
              == [" blocked by", " blockers not fully read"])
        check("an answer without the blockedBy field says not read",
              "blockers not read" in "\n".join(blocker_warnings(
                  ("acme", "app", 7), lambda q, v: {"repository": {"issue": {}}})))
        for status, state, target, code, wrote, text in [
                ("In review", "CLOSED", "done", OK, 1, "'In review' -> 'Done' (read back)"),
                ("In review", "OPEN", "done", REFUSED, 0, "is still open"),
                ("In progress", "CLOSED", "done", REFUSED, 0, "--to review"),
                ("Done", "CLOSED", "done", OK, 0, "already in 'Done'"),
                ("Done", "OPEN", "done", REFUSED, 0, "is still open"),
        ]:
            board = FakeBoard(status, state=state)
            got, said = attempt(board, target)
            check(f"{status} ({state}) -> {target}: exit {code}, {wrote} write(s)",
                  got == code and len(board.writes) == wrote and text in said
                  and (code != OK or board.status[("acme", 1)] == "Done"))
        board = FakeBoard("In progress", state="CLOSED")
        steps = [attempt(board, "review")[0], attempt(board, "done")[0]]
        check("a closed issue left in progress catches up: review, then done",
              steps == [OK, OK] and board.status[("acme", 1)] == "Done" and len(board.writes) == 2)
        board = FakeBoard("In review", state="CLOSED", columns=("Backlog", "Ready", "In progress", "In review"))
        got, said = attempt(board, "done")
        check("a board without a Done column is not determined", got == UNDETERMINED and not board.writes)
        for status, target in [("In progress", "review"), ("Backlog", "in_progress"), ("Done", "ready")]:
            board = FakeBoard(status, blockers=[blocker(3, "OPEN")])
            code, said = attempt(board, target)
            check(f"{status} -> {target} makes no blocker query",
                  board.blocker_queries == 0 and "blocked by" not in said)
        board = FakeBoard(down=True, blockers=[blocker(3, "OPEN")])
        attempt(board, "ready")
        check("an undetermined outcome makes no blocker query", board.blocker_queries == 0)

        config.write_text(base + "extra_projects:\n  - owner: Partner\n    number: 2\n"
                          "  - owner: gone\n    number: 3\n", encoding="utf-8")
        board = FakeBoard(boards=(("acme", 1), ("partner", 2)))
        code, said = attempt(board, "ready")
        check("a mirror is moved too, and one that is missing only warns",
              code == OK and board.status[("partner", 2)] == "Ready"
              and "mirror Partner/2: synced" in said and "mirror gone/3 skipped" in said)
        board = FakeBoard(boards=(("acme", 1), ("partner", 2)))
        check("a refusal on the primary writes to no mirror",
              attempt(board, "in_progress")[0] == REFUSED and not board.writes)

        config.write_text(base + "columns:\n  ready: \"Next up\"   # renamed\ndefaults:\n  status: Todo\n",
                          encoding="utf-8")
        board = FakeBoard("Todo", columns=("Todo", "Next up", "In progress"))
        check("configured column names are honoured",
              attempt(board, "in_progress")[0] == REFUSED and attempt(board, "ready")[0] == OK
              and board.status[("acme", 1)] == "Next up")

        config.unlink()
        check("no config is not determined", attempt(FakeBoard(), "ready")[0] == UNDETERMINED)
        (root.parent / "backlog.yml").write_text(
            "project: {}\n", encoding="utf-8")
        check("a config that names no project is not determined",
              attempt(FakeBoard(), "ready")[0] == UNDETERMINED)
        (root.parent / "backlog.yml").write_text(
            "project:\n  owner: acme\n  number: 1\nworkspace:\n  repos: [app, web]\n"
            "  issues_repo: acme/planning\n", encoding="utf-8")
        check("the workspace config answers for a repository without one, and from the workspace root",
              attempt(FakeBoard(), "ready")[0] == OK
              and attempt(FakeBoard(), "ready", start=root.parent)[0] == OK)
        inherited = load_config(root)
        check("workspace.issues_repo is where a bare number lives",
              resolve_issue("7", inherited, root) == ("acme", "planning", 7))
        check("a URL and owner/repo#n name their own repository",
              resolve_issue("https://github.com/a/b.c/issues/12", inherited, root) == ("a", "b.c", 12)
              and resolve_issue("a/b#12", inherited, root) == ("a", "b", 12))

    def facts(issue, who=lambda: "me"):
        def run(query, variables):
            if isinstance(issue, BoardError):
                raise issue
            return {"repository": {"issue": issue}}
        return item_facts(("acme", "app", 7), run, who)

    def read_issue(parent=None, parts=0, blocked=(), summary=None, assignees=()):
        nodes = [{"title": f"Dep {i}", "url": f"u{i}", "state": st} for i, st in enumerate(blocked)]
        return {"parent": {"url": parent} if parent else None, "subIssuesSummary": {"total": parts},
                "issueDependenciesSummary": {"blockedBy": summary if summary is not None
                                             else sum(st == "OPEN" for st in blocked)},
                "blockedBy": {"nodes": nodes}, "assignees": {"nodes": [{"login": a} for a in assignees]}}

    got = facts(read_issue(parent="https://github.com/acme/app/issues/1", assignees=["me"]))
    check("read: an item with a parent names it, with its own login and no open blocker",
          got["parent"] == "https://github.com/acme/app/issues/1" and got["open_blockers"] == []
          and got["hidden_blockers"] == 0 and got["assignees"] == ["me"] and got["login"] == "me"
          and got["parts"] == 0 and got["not_read"] == [])
    got = facts(read_issue(parts=3, blocked=["OPEN", "CLOSED"]))
    check("read: an open blocker is listed, a closed one is not, and the parts are counted",
          [b["url"] for b in got["open_blockers"]] == ["u0"] and got["parts"] == 3 and got["parent"] is None)
    got = facts(read_issue(blocked=["CLOSED"], summary=2))
    check("read: a blocker the account cannot see is counted as hidden",
          got["open_blockers"] == [] and got["hidden_blockers"] == 2)
    got = facts(read_issue(assignees=["alice"]))
    check("read: an item assigned to another login shows both logins",
          got["assignees"] == ["alice"] and got["login"] == "me")
    got = facts(read_issue())
    check("read: an item with no links is empty, not unread",
          got["open_blockers"] == [] and got["hidden_blockers"] == 0 and got["parent"] is None
          and got["parts"] == 0 and got["assignees"] == [] and got["not_read"] == [])
    got = facts(BoardError("gh did not answer"))
    check("read: a failed query is null and named, never empty",
          got["open_blockers"] is None and got["parts"] is None and got["assignees"] is None
          and {"open_blockers", "hidden_blockers", "parent", "parts", "assignees"} <= set(got["not_read"])
          and got["login"] == "me")

    def no_login():
        raise BoardError("not logged in")
    got = facts(read_issue(), who=no_login)
    check("read: a failed login is null and named, the links stay read",
          got["login"] is None and got["not_read"] == ["login"] and got["open_blockers"] == [])
    check("read: an answer without the summary names hidden_blockers as not read",
          facts({**read_issue(), "issueDependenciesSummary": None})["not_read"] == ["hidden_blockers"])

    parsed = parse_config("a:\n  b: 1 # one\n  c: 'x # y'\nd: []\ne:\n- k: v\n  n: 2\n- k: w\nf: [p, q]\n"
                          "g:\n  - plain   # note: with a colon\n  - other\nh:\n")
    check("the config reader reads maps, comments, quotes and lists",
          parsed == {"a": {"b": 1, "c": "x # y"}, "d": [], "e": [{"k": "v", "n": 2}, {"k": "w"}],
                     "f": ["p", "q"], "g": ["plain", "other"], "h": None})
    print()
    if failed:
        print("selftest FAILED: " + "; ".join(failed))
        return 1
    print(f"selftest OK: {count} decisions")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    parser = argparse.ArgumentParser(description="Move an issue's Project card one column forward.")
    parser.add_argument("issue", help="number, owner/repo#n or issue URL")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--to", choices=TARGETS)
    action.add_argument("--read", action="store_true", help="read links, assignees and login; move nothing")
    args = parser.parse_args()
    if args.read:
        return read(args.issue, Path.cwd())
    return move(args.issue, args.to, Path.cwd())


if __name__ == "__main__":
    sys.exit(main())
