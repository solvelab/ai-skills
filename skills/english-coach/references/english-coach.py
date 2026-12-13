#!/usr/bin/env python3
"""The English coach behind the card: picks the exercise, grades the answer and records the result.

The card (`plugin-hooks/learning/register.tsx` of this repository) sends one JSON request and draws the one it gets
back. Nothing here is seen by the model.

    request   {"action": ..., "question": the one on screen or null, "answer": text}
        show            the question on screen again, or the next one
        answer          grades; right moves the item one step, wrong shows the model sentence
        skip            another open item, and nothing is recorded
        easier, harder  the level, at once
        pause, resume   for every session, until the other one
    response  {"paused", "status", "lead", "lines", "ask", "options", "question"}

FIRST CONTACT: the level is asked. Four placement questions can lower what the learner said, never raise it, and
"zero" is taken as it is. Only "não sei" climbs.

STEPS: recognize, swap, build, use. After the last one the item is learned and comes back after 1, 3, 7, 14, 30
and 60 days; wrong in a review, it is learned again from its last step. Up to three items are open at a time.

LEVEL: up one when every item of the level is learned; down one after four wrong answers in a row. Where the
whole level was learned before (the learner came back down to it), four right answers in a row move it up.

GRADING: exact, after case, accents, punctuation and contractions are evened out.

STATE: `$CLAUDE_PLUGIN_DATA/english-coach/events.jsonl`, one line per result, level change or pause, only appended and
replayed on every run. It grows by one short line per answer. A line that does not parse is dropped alone. It never
holds what the learner typed. The file is 0600, its directory 0700.

WHAT THIS DOES NOT COVER
    - Another right way to say it: only the answers the deck lists are right.
    - The quality of the English. The self-test checks the shape and the words of the deck, a person its content.

Modes: (default) read one request from stdin   |   --selftest check the deck and the decisions, in a temporary
directory.
"""

import json
import os
import re
import sys
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

DECK = Path(__file__).resolve().with_name("deck.json")
UNSURE = "não sei"
ACTIONS = ("show", "answer", "skip", "easier", "harder", "pause", "resume")
STEPS = ("recognize", "swap", "build", "use")
INTERVALS = (1, 3, 7, 14, 30, 60)   # days until a learned item is asked again
OPEN_LIMIT = 3
STREAK = 4                          # answers in a row that move the level
PLACEMENT_LENGTH = 4

CONTRACTIONS = [(re.compile(pattern), full) for pattern, full in (
    (r"\bcan(?:no|')?t\b", "can not"),
    (r"\bwon'?t\b", "will not"),
    (r"\b(do|does|did|is|are|was|were|has|have|had|could|would|should)n'?t\b", r"\1 not"),
    (r"\bi'?m\b", "i am"),
    (r"\b(what|that)'?s\b", r"\1 is"),
    (r"\b(it|he|she|there|here|where|who|how|name)'s\b", r"\1 is"),
    (r"'re\b", " are"), (r"'ve\b", " have"), (r"'ll\b", " will"), (r"'d\b", " would"))]


def plain(text: str) -> str:
    """The form two answers are compared in."""
    text = re.sub("[‘’´`]", "'", text.lower())
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    for pattern, full in CONTRACTIONS:
        text = pattern.sub(full, text)
    return " ".join(re.sub(r"[^\w\s]|_", " ", text.replace("'", "")).split())


def load_deck(path: Path) -> dict:
    """The deck, with what the script derives from it."""
    deck = json.loads(path.read_text(encoding="utf-8"))
    used = {item["level"] for item in deck["items"]}
    deck["levels"] = [level for level in deck["levels"] if level in used]
    deck["by_id"] = {item["id"]: item for item in deck["items"]}
    deck["proper"] = {word for name in deck["names"] for word in plain(name).split()}
    return deck


def steps_of(item: dict) -> list:
    return [step for step in STEPS if step in item]


# --- progress -------------------------------------------------------------------------------------------------

def replay(data: Path, deck: dict) -> dict:
    """The learner's state, from the events in the order they were written."""
    state = {"level": None, "paused": False, "streak": 0, "items": {}}
    try:
        lines = (data / "events.jsonl").read_text(encoding="utf-8", errors="replace").split("\n")
    except FileNotFoundError:
        return state
    for line in lines:
        try:
            event = json.loads(line)
            at = datetime.fromisoformat(event["at"])
            if "paused" in event:
                state["paused"] = event["paused"] is True
            elif "level" in event:
                if event["level"] in deck["levels"]:
                    state.update(level=event["level"], streak=0)
            elif event["item"] in deck["by_id"] and event["result"] in ("right", "wrong"):
                right = event["result"] == "right"
                state["streak"] = max(state["streak"], 0) + 1 if right else min(state["streak"], 0) - 1
                steps = steps_of(deck["by_id"][event["item"]])
                advance(state["items"].setdefault(event["item"], new_progress(steps)), steps, event["step"], right, at)
        except (ValueError, KeyError, TypeError, OverflowError):
            continue
    return state


def new_progress(steps: list) -> dict:
    """`due` is the next review of a learned item; None while it is being learned."""
    return {"step": steps[0], "due": None, "reviews": 0, "lapsed": False, "seen": 0.0}


def advance(progress: dict, steps: list, step: str, right: bool, at: datetime) -> None:
    """Applies one answer. A step that is not the current one is an old card of another session: no effect."""
    if step != progress["step"]:
        return
    progress["seen"] = at.timestamp()
    if not right:
        progress.update(lapsed=progress["lapsed"] or progress["due"] is not None, due=None, reviews=0)
    elif step != steps[-1]:
        progress["step"] = steps[steps.index(step) + 1]
    elif progress["due"] is None or progress["due"] <= at.date():
        progress["due"] = at.date() + timedelta(days=INTERVALS[min(progress["reviews"], len(INTERVALS) - 1)])
        progress["reviews"] += 1


def append(data: Path, now: datetime, **event) -> None:
    """One write on a file opened for appending: two sessions never interleave. A last line cut by a crash is
    closed first, so it does not take this one with it."""
    path = data / "events.jsonl"
    line = json.dumps({"at": now.isoformat(timespec="seconds"), **event}) + "\n"
    if path.exists() and not path.read_bytes().endswith(b"\n") and path.stat().st_size:
        line = "\n" + line
    handle = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(handle, line.encode())
    finally:
        os.close(handle)


# --- what comes next ------------------------------------------------------------------------------------------

def progress_of(state: dict, item: dict) -> dict:
    return state["items"].get(item["id"]) or new_progress(steps_of(item))


def choices(state: dict, deck: dict, today: date) -> "tuple[list, list, list]":
    """Items that are open, due for review, and learned. Nothing above the learner's level; a lower level counts
    as known, so from there only an item that was learned and then missed is open."""
    rank = deck["levels"].index
    reach = [(item, progress_of(state, item)) for item in deck["items"]
             if rank(item["level"]) <= rank(state["level"])]
    learned = [item for item, progress in reach if progress["due"]]
    due = [item for item, progress in reach if progress["due"] and progress["due"] <= today]
    unlearned = [item for item, progress in reach
                 if not progress["due"] and (item["level"] == state["level"] or progress["lapsed"])]
    return unlearned[:OPEN_LIMIT], due, learned


def item_question(state: dict, item: dict, retry: bool = False) -> dict:
    return {"kind": "item", "item": item["id"], "step": progress_of(state, item)["step"], "retry": retry}


def pick(state: dict, deck: dict, previous: "str | None", today: date) -> dict:
    """The item answered longest ago, so a new one first; the one just shown only when it is alone."""
    open_items, due, learned = choices(state, deck, today)
    return item_question(state, min(open_items + due or learned, key=lambda item: (
        item["id"] == previous, progress_of(state, item)["seen"])))


def is_current(question: object, state: dict, deck: dict) -> bool:
    """False for a question the deck no longer has, or that another session already answered."""
    try:
        if question["kind"] == "item":
            return question["step"] == progress_of(state, deck["by_id"][question["item"]])["step"]
        if question["kind"] == "placement":
            return ({question["claimed"], question["top"]} <= set(deck["levels"])
                    and len(question["answers"]) < PLACEMENT_LENGTH)
        return question["kind"] == "level" and state["level"] is None
    except (KeyError, TypeError):
        return False


def placement(deck: dict, claimed: str, top: str, answers: list) -> "tuple[dict, str]":
    """The item to ask now, and the level the answers point to. A right answer goes one level up, a wrong one goes
    one down, never above `top`; the result is the highest level with at least as many right answers as wrong ones."""
    levels, at, score, asked = deck["levels"], deck["levels"].index(claimed), Counter(), Counter()
    for right in answers:
        score[at] += 1 if right else -1
        asked[at] += 1
        at = min(max(at + (1 if right else -1), 0), levels.index(top))
    pool = [item for item in deck["items"] if item["level"] == levels[at]]
    reached = max((level for level in score if score[level] >= 0), default=0) if answers else at
    return pool[asked[at] % len(pool)], levels[reached]


# --- grading --------------------------------------------------------------------------------------------------

def grade(line: str, item: dict, step: str) -> bool:
    text = plain(line)
    if step == "recognize":
        return text == plain(item["recognize"]["answer"])
    if step == "swap":   # the words alone, or with the words around them
        return any(f" {text} " in f" {plain(item['swap']['prompt'].replace('___', answer))} "
                   and f" {plain(answer)} " in f" {text} " for answer in item["swap"]["answers"])
    if step == "build":
        return text in [plain(answer) for answer in [item["sentence"], *item["build"]["answers"]]]
    said = text.split()
    before, after = (plain(part).split() for part in item["use"]["pattern"].split("{slot}"))
    return (len(said) > len(before) + len(after) and said[:len(before)] == before
            and said[len(said) - len(after):] == after)


# --- what the learner reads -----------------------------------------------------------------------------------

def render(question: dict, deck: dict) -> dict:
    """The lines of the card, its question, and the options to press, if it has them."""
    if question["kind"] == "level":
        return {"lines": [], "ask": "Qual é o seu nível de inglês?", "options": deck["levels"] + [UNSURE]}
    if question["kind"] == "placement":
        item, _ = placement(deck, question["claimed"], question["top"], question["answers"])
        # A question about one word needs the sentence; one that asks for the whole chunk would have it answered there.
        whole = plain(item["recognize"]["answer"]) == plain(item["chunk"])
        return {"lines": [f"Teste de nível, {len(question['answers']) + 1} de {PLACEMENT_LENGTH}"]
                + ([] if whole else [item["sentence"]]),
                "ask": sentence_case(item["recognize"]["ask"]), "options": item["recognize"]["options"] + [UNSURE]}
    item, step = deck["by_id"][question["item"]], question["step"]
    if step == "recognize":
        return {"lines": [f"{item['chunk']} = {item['meaning']}", item["translation"], item["sentence"]],
                "ask": sentence_case(item["recognize"]["ask"]), "options": item["recognize"]["options"]}
    lines = [item["translation"]]
    if step == "swap":
        lines.append(f"{item['swap']['prompt']} ({item['swap']['hint']})")
    if question["retry"]:
        lines.append(f"Modelo: {item['sentence']}")
    return {"lines": lines, "options": [], "ask": {
        "swap": "Complete a frase.", "build": "Escreva a frase em inglês.",
        "use": f"Em inglês. {item.get('use', {}).get('ask')}"}[step]}


def sentence_case(text: str) -> str:
    return text[:1].upper() + text[1:]


def verdict(item: dict, step: str, right: bool) -> str:
    if right and step == "use":   # the learner's own words are not repeated
        return f"✅ {item['chunk']} = {item['meaning']}"
    return f"{'✅' if right else 'Ainda não. O modelo é:'} {item['sentence']} = {item['translation']}"


def status(state: dict, deck: dict, today: date) -> str:
    if state["level"] is None:
        return ""
    _, due, learned = choices(state, deck, today)
    return f"nível {state['level']} · aprendidos: {len(learned)} · para rever: {len(due)}"


# --- one request ----------------------------------------------------------------------------------------------

def respond(request: dict, data: Path, now: datetime, deck_path: Path = DECK) -> dict:
    action, question = request["action"], request.get("question")
    if action not in ACTIONS:
        raise ValueError(f"unknown action: {action}")
    deck, today = load_deck(deck_path), now.date()
    data.mkdir(mode=0o700, parents=True, exist_ok=True)
    state = replay(data, deck)
    lead = upcoming = None

    def record(**event):
        append(data, now, **event)
        state.update(replay(data, deck))

    def move(offset):
        """Changes the level by one, and says whether there was one to go to."""
        target = deck["levels"].index(state["level"] or deck["levels"][0]) + offset
        if not 0 <= target < len(deck["levels"]):
            return False
        record(level=deck["levels"][target])
        return True

    if action in ("pause", "resume") and state["paused"] != (action == "pause"):
        record(paused=action == "pause")
    if state["paused"]:
        return {"paused": True, "status": "", "lead": None, "lines": [], "ask": "", "options": [], "question": None}
    if not is_current(question, state, deck):
        question = None
    kind = question and question["kind"]

    if action in ("easier", "harder"):
        moved = move(-1 if action == "easier" else 1)
        if state["level"] is None:
            record(level=deck["levels"][0])
        lead = (f"Nível agora: {state['level']}." if moved else
                f"Nível {state['level']}: já é o mais {'fácil' if action == 'easier' else 'difícil'}.")
    elif action != "answer":
        upcoming = question if action != "skip" or kind != "item" else None
    elif kind == "level":
        claims = {**{plain(level): level for level in deck["levels"]}, plain(UNSURE): deck["levels"][0]}
        said = plain(request["answer"])
        if said not in claims:
            lead, upcoming = "Escolha um dos níveis.", question
        else:
            record(level=claims[said])
            if said == plain(deck["levels"][0]):   # nothing below it to correct to
                lead = f"Nível {state['level']} anotado. Vamos do começo."
            else:
                lead = f"Nível {state['level']} anotado. Agora {PLACEMENT_LENGTH} perguntas curtas para conferir."
                top = deck["levels"][-1] if said == plain(UNSURE) else state["level"]
                upcoming = {"kind": "placement", "claimed": state["level"], "top": top, "answers": []}
    elif kind == "placement":
        item, _ = placement(deck, question["claimed"], question["top"], question["answers"])
        right = grade(request["answer"], item, "recognize")
        question = {**question, "answers": question["answers"] + [right]}
        lead = verdict(item, "recognize", right)
        if len(question["answers"]) < PLACEMENT_LENGTH:
            upcoming = question
        else:
            _, level = placement(deck, question["claimed"], question["top"], question["answers"])
            if level != state["level"]:
                record(level=level)
            lead += f"\nSeu nível: {level}."
    elif kind == "item":
        item, step = deck["by_id"][question["item"]], question["step"]
        right = grade(request["answer"], item, step)
        was_learned = progress_of(state, item)["due"]
        record(item=item["id"], step=step, result="right" if right else "wrong")
        lead = verdict(item, step, right)
        complete = all(progress_of(state, other)["due"] for other in deck["items"] if other["level"] == state["level"])
        finished = item["level"] == state["level"] and progress_of(state, item)["due"] and not was_learned
        if right and complete and (finished or state["streak"] >= STREAK):
            lead += f"\nNível novo: {state['level']}." if move(1) else ""
        elif not right and state["streak"] <= -STREAK and move(-1):
            lead += f"\nVamos com frases mais fáceis, nível {state['level']}."
        elif not right:
            lead += "\nTente de novo."
            upcoming = item_question(state, item, retry=True)

    if upcoming is None and state["level"] is None:
        upcoming = {"kind": "level"}
    if upcoming is None:
        upcoming = pick(state, deck, question["item"] if kind == "item" else None, today)
    return {"paused": False, "status": status(state, deck, today), "lead": lead, **render(upcoming, deck),
            "question": upcoming}


# --- self-test ------------------------------------------------------------------------------------------------

def answer_to(question: dict, deck: dict) -> str:
    """A right answer to any exercise."""
    if question["kind"] == "level":
        return deck["levels"][0]
    if question["kind"] == "placement":
        return placement(deck, question["claimed"], question["top"], question["answers"])[0]["recognize"]["answer"]
    part = deck["by_id"][question["item"]][question["step"]]
    return {"recognize": part.get("answer"), "swap": part.get("answers", [""])[0], "build": part.get("answers", [""])[0],
            "use": part.get("pattern", "").replace("{slot}", "Zanzibarra")}[question["step"]]


def deck_problems(deck: dict) -> dict:
    """What is wrong with a deck: {check: [ids]}."""
    found = {name: [] for name in ("ids are unique", "levels are known, easiest first", "the recognize answer is one option",
                                   "the swap answer rebuilds the sentence", "the build answers grade as right",
                                   "the use pattern matches the sentence", "a card never shows an untaught word")}
    known = deck["proper"] | {word for item in deck["items"][:OPEN_LIMIT] for word in plain(item["chunk"]).split()}
    # the first items open together, so their questions offer each other's words
    ranks = [deck["levels"].index(item["level"]) if item["level"] in deck["levels"] else -1 for item in deck["items"]]
    for position, item in enumerate(deck["items"]):
        def need(name, ok, detail=""):
            if not ok:
                found[name].append(f"{item['id']}{detail}")
        known |= set(plain(item["chunk"]).split())
        sentence, recognize, swap = plain(item["sentence"]), item["recognize"], item["swap"]
        options = [plain(option) for option in recognize["options"]]
        need("ids are unique", [other["id"] for other in deck["items"]].count(item["id"]) == 1)
        need("levels are known, easiest first", ranks[position] >= max(ranks[:position], default=0))
        need("the recognize answer is one option", options.count(plain(recognize["answer"])) == 1
             and len(set(options)) == len(options) >= 2 and all(options))
        need("the swap answer rebuilds the sentence", swap["prompt"].count("___") == 1 and swap["answers"]
             and plain(swap["prompt"].replace("___", swap["answers"][0])) == sentence
             and all(grade(answer, item, "swap") for answer in swap["answers"]))
        need("the build answers grade as right", sentence in map(plain, item["build"]["answers"])
             and all(grade(answer, item, "build") for answer in item["build"]["answers"]))
        english = [item["sentence"], swap["prompt"], swap["answers"][0]]   # the other accepted answers are never shown
        english += recognize["options"]
        if "use" in item:
            single = item["use"]["pattern"].count("{slot}") == 1
            need("the use pattern matches the sentence", single and grade(item["sentence"], item, "use"))
            english.append(item["use"]["pattern"].replace("{slot}", " "))
        unknown = {word for text in english for word in plain(text).split()} - known
        need("a card never shows an untaught word", not unknown, f" {sorted(unknown)}")
    return found


def selftest() -> int:
    import shutil
    import subprocess
    import tempfile
    from concurrent.futures import ThreadPoolExecutor
    os.umask(0o077)
    failed, count = [], 0

    def check(name, ok):
        nonlocal count
        count += 1
        print(f"  {'OK     ' if ok else 'FAILED '} {name}")
        if not ok:
            failed.append(name)

    def noun(level, word, meaning):
        return {"id": word, "level": level, "chunk": f"a {word}", "meaning": meaning, "sentence": f"I see a {word}.",
                "translation": f"Eu vejo {meaning}.", "build": {"answers": [f"I see a {word}"]},
                "recognize": {"ask": "qual palavra é o \"vejo\"?", "options": [word, "see", "I"], "answer": "see"},
                "swap": {"prompt": "I see a ___.", "hint": meaning, "answers": [word]}}

    def named(level, chunk, meaning, start):
        return {"id": start, "level": level, "chunk": chunk, "meaning": meaning, "sentence": f"{chunk} Rex.",
                "translation": f"{meaning} Rex.", "build": {"answers": [f"{chunk} Rex"]},
                "recognize": {"ask": f"como se diz \"{meaning}\" em inglês?", "options": [chunk, "a cat"], "answer": chunk},
                "swap": {"prompt": "___ Rex.", "hint": meaning, "answers": [chunk]},
                "use": {"ask": "Agora com outro nome.", "pattern": chunk + " {slot}"}}

    toy = {"levels": ["zero", "A1", "A2", "B1"], "names": ["Rex"], "items": [
        named("zero", "I see", "eu vejo", "see"), noun("zero", "cat", "um gato"), noun("zero", "dog", "um cachorro"),
        noun("zero", "cow", "uma vaca"), noun("zero", "pig", "um porco"), named("A1", "I'm", "eu sou", "am"),
        noun("A1", "bird", "um pássaro"), noun("A2", "fox", "uma raposa"), noun("A2", "hen", "uma galinha"),
        noun("B1", "duck", "um pato"), noun("B1", "test", "um teste")]}

    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        toy_path = tmp / "toy" / "deck.json"
        toy_path.parent.mkdir()
        toy_path.write_text(json.dumps(toy), encoding="utf-8")
        toy = load_deck(toy_path)
        script = Path(shutil.copy(__file__, toy_path.parent))   # the real entry point, on the toy deck
        start = datetime(2026, 1, 5, 12).astimezone()

        class Learner:
            """One learner in front of one card: a data directory, a clock and the question on screen."""
            made = 0

            def __init__(self, level=None, deck_path=toy_path, data=None):
                Learner.made += 1
                self.data, self.now, self.path = data or tmp / f"data-{Learner.made}" / "coach", start, deck_path
                self.deck, self.card = load_deck(deck_path), {"question": None}
                self.do("show")
                if level:
                    append(self.data, self.now, level=level)
                    self.do("show")

            def do(self, action, answer=None):
                self.now += timedelta(seconds=1)
                self.card = respond({"action": action, "question": self.card["question"], "answer": answer},
                                    self.data, self.now, self.path)
                return self.card

            def say(self, answer):
                return self.do("answer", answer)

            def right(self):
                return self.say(answer_to(self.card["question"], self.deck))

            @property
            def at(self):
                return self.card["question"].get("item"), self.card["question"].get("step")

            def until(self, done):
                """Answers right until `done` holds."""
                for _ in range(400):
                    if done():
                        return self
                    self.right()
                raise AssertionError("never got there")

            def state(self):
                return replay(self.data, self.deck)

            def events(self):
                path = self.data / "events.jsonl"
                return path.read_text(encoding="utf-8").splitlines() if path.exists() else []

        print("the shipped deck")
        shipped = load_deck(DECK)
        for name, where in deck_problems(shipped).items():
            check(name + (f": {'; '.join(where)}" if where else ""), not where)
        wrong = {name: where for name, where in deck_problems(toy).items() if where}
        check(f"the toy deck of this test passes the same checks {wrong or ''}", not wrong)
        for name, key, value in (
                ("ids are unique", "id", "see"), ("levels are known, easiest first", "level", "C2"),
                ("levels are known, easiest first", "level", "B1"),
                ("the recognize answer is one option", "recognize", {"ask": "", "options": ["cat", "see"], "answer": "a"}),
                ("the swap answer rebuilds the sentence", "swap", {"prompt": "I see ___.", "hint": "", "answers": ["cat"]}),
                ("the build answers grade as right", "build", {"answers": ["I see cat"]}),
                ("the use pattern matches the sentence", "use", {"ask": "", "pattern": "I am {slot}"}),
                ("a card never shows an untaught word", "recognize", {"ask": "", "options": ["um gato", "see"], "answer": "um gato"}),
                ("a card never shows an untaught word", "recognize", {"ask": "", "options": ["cat", "one"], "answer": "cat"})):
            broken = json.loads(toy_path.read_text(encoding="utf-8"))
            broken["items"][1][key] = value
            (tmp / "broken.json").write_text(json.dumps(broken), encoding="utf-8")
            check(f"the check finds a broken deck: {name} ({key} {value!r})",
                  deck_problems(load_deck(tmp / "broken.json"))[name])
        learner, met, most = Learner("zero", DECK), set(), 0
        for _ in range(len(shipped["items"]) * 12):
            item, step = learner.at
            if item not in met and step != "recognize":
                break
            met.add(item)
            most = max(most, len(choices(learner.state(), shipped, start.date())[0]))
            learner.right()
        check(f"a learner who always answers right learns all {len(shipped['items'])} items, each from recognize",
              met == set(shipped["by_id"]) and all(p["due"] for p in learner.state()["items"].values()))
        check(f"never more than {OPEN_LIMIT} open items", 0 < most <= OPEN_LIMIT)
        check("with everything learned, the card repeats a learned item",
              learner.at[0] in shipped["by_id"] and learner.at[1] != "recognize")
        hidden = [f"{item['id']}/{step}" for item in shipped["items"] for step in steps_of(item)
                  if plain(item["sentence"]) not in plain(" ".join(render(
                      {"kind": "item", "item": item["id"], "step": step, "retry": True}, shipped)["lines"]))]
        check(f"a retry always shows the model {hidden or ''}", not hidden)

        print("steps and reviews")
        learner = Learner("zero")
        check("a new item starts at recognize, with its meaning and options to press", learner.at == ("see", "recognize")
              and "I see = eu vejo" in learner.card["lines"] and "I see" in learner.card["options"])
        for step, following in (("recognize", "swap"), ("swap", "build"), ("build", "use")):
            got = learner.until(lambda: learner.at == ("see", step)).right()
            check(f"right at {step} goes to {following}",
                  "✅" in got["lead"] and learner.state()["items"]["see"]["step"] == following)
        learner.until(lambda: learner.at == ("see", "use")).right()
        day = learner.now.date()
        check("right at the last step: learned, back tomorrow",
              learner.state()["items"]["see"]["due"] == day + timedelta(days=1))
        check("learning one opens the next", "cow" in [i["id"] for i in choices(learner.state(), toy, day)[0]])
        learner = Learner("zero")
        got = learner.until(lambda: learner.at == ("cat", "swap")).say("dog")
        check("wrong: the model, an invitation, and the same step at once",
              "I see a cat. = Eu vejo um gato." in got["lead"] and "Tente de novo" in got["lead"]
              and "Modelo: I see a cat." in got["lines"] and learner.at == ("cat", "swap"))
        before = learner.events()
        check("skipping records nothing and brings another item", learner.do("skip") and learner.at[0] != "cat"
              and learner.events() == before)
        other = Learner(data=learner.data)
        check("another session goes on from there", other.state()["items"]["cat"]["step"] == "swap" and other.at[0])
        stale = dict(other.card["question"])
        other.right()
        other.card = {"question": stale}
        check("a question another session answered is not asked again", other.do("show")["question"] != stale)
        kept = other.card["question"]
        check("showing the card again keeps its question", other.do("show")["question"] == kept)

        progress, day, waits = new_progress(["recognize", "use"]), start, []
        advance(progress, ["recognize", "use"], "recognize", True, day)
        for _ in range(8):
            advance(progress, ["recognize", "use"], "use", True, day)
            waits.append((progress["due"] - day.date()).days)
            advance(progress, ["recognize", "use"], "use", True, day)   # again on the same day: no extra growth
            day += timedelta(days=waits[-1])
        check(f"the review intervals are {waits}", waits == [1, 3, 7, 14, 30, 60, 60, 60])
        learner = Learner("zero")
        learner.until(lambda: learner.state()["items"].get("see", {}).get("due"))
        learner.now += timedelta(days=1)
        learner.until(lambda: learner.at[0] == "see")
        check("a due item comes back at its last step", learner.at[1] == "use")
        learner.say("I seeing Curitiba")
        progress = learner.state()["items"]["see"]
        check("wrong in a review: learning again, interval reset",
              progress["due"] is None and progress["reviews"] == 0 and progress["step"] == "use")

        print("grading")
        cat, see, am = (toy["by_id"][name] for name in ("cat", "see", "am"))
        for step, item, line, expected in (
                ("recognize", cat, " SEE! ", True), ("recognize", cat, "I", False), ("recognize", cat, "", False),
                ("swap", cat, "cat", True), ("swap", cat, "a cat", True), ("swap", cat, "I see a cat.", True),
                ("swap", cat, "see a", False), ("swap", cat, "dog", False), ("swap", cat, "", False),
                ("build", cat, "i see a cat", True), ("build", cat, "I see cat", False),
                ("build", am, "I am Rex", True), ("build", am, "I’m Rex!", True), ("build", am, "im rex", True),
                ("use", see, "I see São Paulo", True), ("use", see, "I see", False), ("use", see, "see Rex", False)):
            check(f"{step}: {line!r} is {'right' if expected else 'wrong'}", grade(line, item, step) is expected)

        print("level")
        learner = Learner()
        check("first contact asks the level",
              learner.card["options"] == ["zero", "A1", "A2", "B1", UNSURE] and not learner.events())
        check("an answer that is no level asks again", learner.say("abacaxi")["question"] == {"kind": "level"}
              and not learner.events() and learner.do("skip")["question"] == {"kind": "level"})
        check("who says zero starts at zero, with no test",
              learner.say("Zero")["question"]["kind"] == "item" and learner.state()["level"] == "zero")
        for claim, answers, expected in (
                ("A1", "RWRW", "zero"), ("A1", "RRRR", "A1"), (UNSURE, "RRRR", "B1"), ("B1", "WWWW", "zero"),
                ("B1", "RRRR", "B1"), (UNSURE, "RWRW", "zero"), ("A2", "WRWR", "A1"), ("b1", "WRWR", "A2")):
            learner = Learner()
            asked = "Teste de nível, 1 de 4" in learner.say(claim)["lines"]
            for answer in answers:
                got = learner.right() if answer == "R" else learner.say(UNSURE)
            check(f"placement: says {claim}, answers {answers}, gets {expected}",
                  asked and f"Seu nível: {expected}." in got["lead"] and learner.state()["level"] == expected
                  and learner.card["question"]["kind"] == "item")
        learner = Learner("A1")
        check("a lower level counts as known", learner.at[0] == "am")
        check("harder acts at once", "Nível agora: A2." in learner.do("harder")["lead"] and learner.at[0] == "fox")
        learner.do("easier")
        check("easier acts at once", "Nível agora: zero." in learner.do("easier")["lead"] and learner.at[0] == "see")
        check("there is nothing easier than the first level",
              "já é o mais fácil" in learner.do("easier")["lead"] and learner.state()["level"] == "zero")
        check("the status", learner.card["status"] == "nível zero · aprendidos: 0 · para rever: 0")
        before = learner.do("pause") and learner.events()
        check("paused: silent in every session, whatever is asked, until resumed",
              all(learner.do(action, "x")["paused"] for action in ACTIONS if action != "resume")
              and Learner(data=learner.data).card["paused"] and learner.events() == before
              and not learner.do("resume")["paused"] and learner.at[0] == "see")
        learner = Learner("A1")
        for _ in range(STREAK):
            got = learner.say("errado")
        check(f"{STREAK} wrong in a row go one level down",
              learner.state()["level"] == "zero" and "nível zero" in got["lead"] and learner.at[0] == "see")
        learner = Learner("zero")
        learner.until(lambda: learner.state()["level"] != "zero")
        check("every item of the level learned: one level up", learner.state()["level"] == "A1"
              and learner.at[0] == "am" and len(learner.state()["items"]) == 5)
        learner.do("easier"), learner.right()
        stayed = learner.state()["level"]
        for _ in range(STREAK - 1):
            learner.right()
        check(f"back on a learned level, it takes {STREAK} right in a row to leave",
              (stayed, learner.state()["level"]) == ("zero", "A1"))

        print("damage, privacy and two sessions")
        learner = Learner("zero")
        learner.right()
        good = learner.state()
        with open(learner.data / "events.jsonl", "ab") as stream:
            stream.write(b'\xff\n{"at": "x"}\n[]\n{"at": "2026-01-05T12:00:00-03:00", "item": "gone", "step": "x", '
                         b'"result": "right"}\n{"at": "2026-01-05T12:0')
        check("broken lines are dropped alone", learner.state() == good)
        append(learner.data, learner.now, level="A1")
        check("a line cut by a crash does not take the next one", learner.state()["level"] == "A1")
        for broken in (None, {}, [], "x", {"kind": "item", "item": "gone", "step": "swap"}, {"kind": "placement"},
                       {"kind": "placement", "claimed": "C2", "top": "A1", "answers": []}):
            learner.card = {"question": broken}
            check(f"a question that makes no sense gets a new one: {broken}", learner.do("show")["question"]["kind"] == "item")
        learner = Learner("zero")
        for _ in range(60):
            learner.right()
        written = (learner.data / "events.jsonl").read_text(encoding="utf-8").lower()
        check("what the learner typed is in no file", len(learner.events()) > 60 and "zanzibarra" not in written
              and [path.name for path in learner.data.iterdir()] == ["events.jsonl"])
        check("the file is 0600 and its directory 0700", (learner.data.stat().st_mode & 0o777, (
            learner.data / "events.jsonl").stat().st_mode & 0o777) == (0o700, 0o600))

        def real(root, request, entry=script):
            env = {name: value for name, value in os.environ.items() if not name.startswith("CLAUDE")}
            return subprocess.run([sys.executable, str(entry)], input=request, capture_output=True, text=True,
                                  encoding="utf-8", check=False, env={**env, **({"CLAUDE_PLUGIN_DATA": str(root)} if root else {})})

        got = real(tmp / "real", '{"action": "show"}', __file__)
        check("the real entry point answers with the shipped deck",
              got.returncode == 0 and json.loads(got.stdout)["question"] == {"kind": "level"})
        for name, root, request in (("no data folder", None, '{"action": "show"}'), ("no JSON", tmp / "real", "x"),
                                    ("an unknown action", tmp / "real", '{"action": "x"}')):
            got = real(root, request)
            check(f"a clean failure: {name}", got.returncode == 1 and not got.stdout and got.stderr.count("\n") == 1)
        learner = Learner("zero")
        request = json.dumps({"action": "answer", "question": learner.card["question"], "answer": "I see"})
        with ThreadPoolExecutor(6) as pool:
            root = learner.data.parent
            learner.data.rename(root / "english-coach")
            codes = [got.returncode for got in pool.map(lambda _: real(root, request), range(6))]
        lines = (root / "english-coach" / "events.jsonl").read_text(encoding="utf-8").splitlines()
        # One of them answers first; a session that reads it later is given another question instead.
        check("six sessions at once answer without breaking a line",
              codes == [0] * 6 and all(map(json.loads, lines)) and 2 <= len(lines) <= 7)
        with ThreadPoolExecutor(6) as pool:
            list(pool.map(lambda _: append(root, start, level="zero"), range(60)))
        # Two that arrive on an empty file may leave a blank line between them, which the reading drops.
        check("lines written at once are all kept",
              len([line for line in (root / "events.jsonl").read_text().splitlines() if line]) == 60)

    print(f"selftest {'FAILED: ' + '; '.join(failed) if failed else 'OK'}: {count} checks")
    return 1 if failed else 0


def main() -> int:
    if sys.argv[1:] == ["--selftest"]:
        return selftest()
    try:
        data = Path(os.environ["CLAUDE_PLUGIN_DATA"]) / "english-coach"
        card = respond(json.loads(sys.stdin.buffer.read()), data, datetime.now().astimezone())
    except Exception as error:   # the card logs this line and stays away; the work goes on
        print(f"english-coach: {type(error).__name__}: {error}", file=sys.stderr)
        return 1
    print(json.dumps(card))
    return 0


if __name__ == "__main__":
    sys.exit(main())
