#!/usr/bin/env python3
"""UserPromptSubmit hook — hands the assistant one short English exercise for the end of its reply.

On every prompt it grades the learner's answer to the previous exercise, records the result, picks the next
chunk from `deck.json` (beside this file) and writes the whole block. The model only copies the block, so the
words stay inside what was taught, whatever the model is.

    first contact                         the level is asked; four placement questions can lower what the learner
                                          said, never raise it, and "zero" is taken as it is. Only "não sei" climbs
    an answer to the pending exercise     graded; right moves the item one step, wrong shows the model sentence
    a control phrase, alone in a prompt   easier, harder, pause, resume or status, in the same turn
    any other prompt                      nothing is recorded, and another open item gets its turn
    paused, unattended, subagent, slash command, or a prompt written by the harness       silent

STEPS: recognize, swap, build, use. After the last one the item is learned and comes back after 1, 3, 7, 14, 30
and 60 days; wrong in a review, it is learned again from its last step. Up to three items are open at a time.

LEVEL: up one when every item of the level is learned; down one after four wrong answers in a row. Where the
whole level was learned before (the learner came back down to it), four right answers in a row move it up.

AN ANSWER is the first line of the prompt. Right is exact, after case, accents, punctuation and contractions are
evened out. Wrong needs an attempt at the pending exercise: another of its options, one or two words the deck
teaches, or a sentence close to the model one. A doubt is never an answer: an ignored answer costs one more
block, and a request about the work read as an answer could cost the request.

STATE: `$CLAUDE_PLUGIN_DATA/english-coach/`; without the variable the hook does nothing.
    events.jsonl      one line per result, level change or pause, only appended, replayed on every run. It grows
                      by one short line per answer. A line that does not parse is dropped alone.
    pending/<hash>    the exercise waiting for an answer and when each item was shown, one file per session, named
                      by a hash of the session id, replaced atomically, deleted after seven days without a prompt.
Neither holds prompt text, the learner's own words in `use`, or the session id. Files are 0600, directories 0700.

WHAT THIS DOES NOT COVER
    - Whether the model copies the block, or keeps it out of a security warning: the text asks, nothing checks.
    - An unattended session the harness does not mark. CLAUDE_CODE_SESSION_ATTENDED is undocumented; it was "0"
      in `claude -p` and "1" in an attended session of Claude Code 2.1.318. Its absence means attended.
    - An answer inside a longer line ("in, e roda os testes") or with an introduction ("acho que é in"): ignored.
    - A prompt sent while the assistant still works: it replaces an exercise the learner has not seen yet.
    - The quality of the English. The self-test checks the shape and the words of the deck, a person its content.

Modes: (default) read one payload from stdin   |   --selftest check the deck and the decisions, in a temporary
directory.
"""

import hashlib
import json
import os
import re
import sys
import tempfile
import unicodedata
from collections import Counter
from datetime import date, datetime, timedelta
from difflib import SequenceMatcher
from pathlib import Path

EVENT = "UserPromptSubmit"
DECK = Path(__file__).resolve().with_name("deck.json")
TITLE = "🇺🇸 Inglês de hoje"
UNSURE = "não sei"
STEPS = ("recognize", "swap", "build", "use")
INTERVALS = (1, 3, 7, 14, 30, 60)   # days until a learned item is asked again
OPEN_LIMIT = 3
STREAK = 4                          # answers in a row that move the level
PLACEMENT_LENGTH = 4
IGNORED_LIMIT = 2                   # times a level or placement question is ignored before the coach moves on
PENDING_DAYS = 7
ANSWER_LIMIT = 300                  # characters of the first line; a longer one is not an answer

REMINDER = re.compile(r"<system-reminder\b[^>]*>(?:(?!</system-reminder>).)*</system-reminder>\s*", re.DOTALL)
HARNESS = re.compile(   # after any number of closed tags, which the harness puts before its own notices
    r"\s*(?:<([\w-]+)\b[^>]*>(?:(?!</\1>).)*</\1>\s*)*(?:<system-reminder\b[^>]*>\s*)?"
    r"(?:<task-notification|\[SYSTEM NOTIFICATION|Another Claude session sent a message)", re.DOTALL)
SLASH = re.compile(r"/[\w:.-]+(\s|$)")

# Matched against the whole prompt after `plain`, so lower case and without accents or punctuation.
CONTROLS = {name: re.compile(pattern) for name, pattern in {
    "pause": r"pausar|(?:pausar?|parar|desligar?) (?:o )?ingles|ingles (?:pausar?|parar|desligar?)",
    "resume": r"(?:re)?(?:ligar?|ativar?|retomar?) (?:o )?ingles|ingles (?:re)?(?:ligar?|ativar?|retomar?)",
    "easier": r"(?:(?:deixar? )?(?:o )?ingles )?mais facil",
    "harder": r"(?:(?:deixar? )?(?:o )?ingles )?mais dificil",
    "status": r"(?:ingles )?como (?:eu )?(?:(?:estou|to) indo|(?:estou|to|vou)(?: indo)? (?:no|com o|em) ingles)",
}.items()}

CONTRACTIONS = [(re.compile(pattern), full) for pattern, full in (
    (r"\bcan(?:no|')?t\b", "can not"),
    (r"\bwon'?t\b", "will not"),
    (r"\b(do|does|did|is|are|was|were|has|have|had|could|would|should)n'?t\b", r"\1 not"),
    (r"\bi'?m\b", "i am"),
    (r"\b(what|that)'?s\b", r"\1 is"),
    (r"\b(it|he|she|there|here|where|who|how|name)'s\b", r"\1 is"),
    (r"'re\b", " are"), (r"'ve\b", " have"), (r"'ll\b", " will"), (r"'d\b", " would"))]

# English words the deck may teach and a person may also send alone, or first, to ask for work. They never make a
# wrong answer; the right answer of an exercise is still right.
ALONE = frozenset(
    "a again all both build clean commit continue debug deploy done fix go good great help later merge next no ok okay "
    "perfect proceed pull push retry review run skip start status stop test tests thanks undo wait yes".split())
FIRST = (ALONE - {"a"}) | frozenset(
    "add change check close create delete do explain find install make move open read remove rename save search send show "
    "try update use write".split())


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
    deck["taught"] = {word for item in deck["items"] for word in plain(item["chunk"]).split()}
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
    """Applies one answer. A step that is not the current one is an old block of another session: no effect."""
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


# --- the exercise waiting for an answer, one file per session -------------------------------------------------

def read_pending(path: Path, deck: dict) -> "dict | None":
    """None for a file that is broken or that names something the deck no longer has."""
    try:
        pending = json.loads(path.read_text(encoding="utf-8"))
        question, shown = pending["question"], pending["shown"]
        valid = isinstance(question["ignored"], int) and all(isinstance(at, (int, float)) for at in shown.values())
        if question["kind"] == "item":
            valid = valid and question["step"] in steps_of(deck["by_id"][question["item"]])
        elif question["kind"] == "placement":
            valid = (valid and {question["claimed"], question["top"]} <= set(deck["levels"])
                     and isinstance(question["answers"], list))
        else:
            valid = valid and question["kind"] == "level"
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
    return pending if valid else None


def read_sessions(folder: Path, deck: dict, now: datetime) -> dict:
    """Every session's pending file, deleting the ones nobody used for PENDING_DAYS."""
    sessions = {}
    for path in folder.iterdir():
        try:
            old = now.timestamp() - path.stat().st_mtime > PENDING_DAYS * 86400
            if old:
                path.unlink()
        except FileNotFoundError:   # another session deleted or replaced it
            continue
        pending = None if old or path.name.startswith("tmp") else read_pending(path, deck)   # tmp: not replaced yet
        if pending:
            sessions[path.name] = pending
    return sessions


def write_pending(path: Path, question: dict, shown: dict, now: datetime) -> None:
    handle, temporary = tempfile.mkstemp(dir=path.parent)
    with os.fdopen(handle, "w", encoding="utf-8") as stream:
        json.dump({"question": question, "shown": shown}, stream)
    os.utime(temporary, (now.timestamp(), now.timestamp()))
    os.replace(temporary, path)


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
    return {"kind": "item", "ignored": 0, "item": item["id"], "step": progress_of(state, item)["step"], "retry": retry}


def pick(state: dict, deck: dict, seen: dict, previous: "str | None", today: date) -> dict:
    """The item shown longest ago, so a new one first; the one just shown only when it is alone."""
    open_items, due, learned = choices(state, deck, today)
    return item_question(state, min(open_items + due or learned, key=lambda item: (
        item["id"] == previous, max(seen.get(item["id"], 0.0), progress_of(state, item)["seen"]))))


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

def resembles(said: list, model: list, deck: dict) -> bool:
    """An attempt at the model sentence: nearly the same letters, the same words in another order, or the same start
    and most of the words. Proper names are left out: "eu moro em São Paulo" is not close to English for them."""
    if said[0] in FIRST and said[0] != model[0]:
        return False
    said, model = ([word for word in words if word not in deck["proper"]] for words in (said, model))
    if not said or not model:
        return False
    shared = sum((Counter(said) & Counter(model)).values())
    return (SequenceMatcher(None, " ".join(said), " ".join(model)).ratio() >= 0.75
            or sorted(said) == sorted(model)
            or (said[0] == model[0] and shared >= 2 and shared >= 0.6 * max(len(said), len(model))))


def grade(line: str, item: dict, step: str, deck: dict) -> "bool | None":
    """True, False, or None for a line that is not an attempt at this exercise."""
    text = plain(line)
    said, sentence = text.split(), plain(item["sentence"])
    if not said:
        return None
    if step == "recognize":
        if text not in [plain(option) for option in item["recognize"]["options"]]:
            return None
        return text == plain(item["recognize"]["answer"])
    if step == "swap":
        for answer in item["swap"]["answers"]:   # the word alone, or with the words around it
            whole = plain(item["swap"]["prompt"].replace("___", answer))
            if f" {text} " in f" {whole} " and f" {plain(answer)} " in f" {text} ":
                return True
        # A word alone, or two that are as many as the answer has or that share one with the sentence.
        if (len(line.split()) <= 2 and said[0] not in (FIRST if len(said) > 1 else ALONE)
                and deck["taught"].issuperset(said)
                and (len(said) <= len(plain(item["swap"]["answers"][0]).split()) or set(said) & set(sentence.split()))):
            return False
    if step == "build" and text in [sentence] + [plain(answer) for answer in item["build"]["answers"]]:
        return True
    if step == "use":
        before, after = (plain(part).split() for part in item["use"]["pattern"].split("{slot}"))
        if (len(said) > len(before) + len(after) and said[:len(before)] == before
                and said[len(said) - len(after):] == after):
            return True
        if not after and len(before) > 1 and len(said) <= len(before) + 4:   # the slot is free, so judge the start
            sentence, said = " ".join(before), said[:len(before)]
    asks = item["sentence"].endswith("?")
    return False if line.rstrip().endswith("?") == asks and resembles(said, sentence.split(), deck) else None


# --- what the learner and the model read ----------------------------------------------------------------------

def render(question: dict, deck: dict) -> str:
    if question["kind"] == "level":
        return (f"{TITLE}\nQual é o seu nível de inglês?\n{' · '.join(deck['levels'] + [UNSURE])}\n\n"
                "Responder é opcional. Para parar: pausar inglês.")
    if question["kind"] == "placement":
        item, _ = placement(deck, question["claimed"], question["top"], question["answers"])
        # A question about one word needs the sentence; one that asks for the whole chunk would have it answered there.
        whole = plain(item["recognize"]["answer"]) == plain(item["chunk"])
        shown = "" if whole else f"{item['sentence']}\n\n"
        return (f"{TITLE}\nTeste de nível, {len(question['answers']) + 1} de {PLACEMENT_LENGTH}\n\n{shown}"
                f"Sua vez: {item['recognize']['ask']} {' · '.join(item['recognize']['options'] + [UNSURE])}")
    item, step = deck["by_id"][question["item"]], question["step"]
    if step == "recognize":
        return (f"{TITLE}\n{item['chunk']} = {item['meaning']}\n\n{item['translation']}\n{item['sentence']}\n\n"
                f"Sua vez: {item['recognize']['ask']} {' · '.join(item['recognize']['options'])}")
    model = f"Modelo: {item['sentence']}\n" if question.get("retry") else ""
    ask = {"swap": "Sua vez: complete a frase.", "build": "Sua vez: escreva a frase em inglês.",
           "use": f"Sua vez, em inglês. {item.get('use', {}).get('ask')}"}[step]
    gap = f"{item['swap']['prompt']} ({item['swap']['hint']})\n" if step == "swap" else ""
    return f"{TITLE}\n{item['translation']}\n{gap}{model}\n{ask}"


def verdict(item: dict, step: str, right: bool) -> str:
    if right and step == "use":   # the learner's own words are not repeated
        return f"✅ {item['chunk']} = {item['meaning']}"
    return f"{'✅' if right else 'Ainda não. O modelo é:'} {item['sentence']} = {item['translation']}"


def status(state: dict, deck: dict, seen: dict, today: date) -> str:
    if state["level"] is None:
        return "Inglês: nível ainda não definido."
    open_items, due, learned = choices(state, deck, today)
    started = [item for item in open_items if item["id"] in seen or item["id"] in state["items"]]
    return (f"Inglês: nível {state['level']}. Aprendidos: {len(learned)}. Aprendendo: {len(started)}. "
            f"Para rever hoje: {len(due)}.")


def context(lead: "str | None", block: "str | None") -> dict:
    parts = []
    if lead:
        parts.append("Handled by the English coach. Show this first, exactly:\n" + lead)
        parts.append("If the prompt asks nothing else, reply with only that" + (" and the block." if block else "."))
    if block:
        parts.append("End the final reply to this prompt, no earlier message, with the English block below, copied exactly "
                     "after the content and a blank line. Omit it in a security warning or the confirmation of an "
                     "irreversible action. Never put it in code, commits, PRs, issues, documents or messages to others. "
                     "Do not judge or invent English.\n\n" + block)
    return {"hookSpecificOutput": {"hookEventName": EVENT, "additionalContext": "\n".join(parts)}}


# --- one prompt -----------------------------------------------------------------------------------------------

def evaluate(payload: dict, env: dict, now: datetime, deck_path: Path = DECK) -> "dict | None":
    prompt, session, root = payload.get("prompt"), payload.get("session_id"), env.get("CLAUDE_PLUGIN_DATA")
    if (not root or env.get("CLAUDE_CODE_SESSION_ATTENDED") == "0" or payload.get("agent_id") or not session
            or not isinstance(prompt, str) or HARNESS.match(prompt)):
        return None
    prompt = REMINDER.sub("", prompt).strip()
    if SLASH.match(prompt):
        return None

    deck, data, today = load_deck(deck_path), Path(root) / "english-coach", now.date()
    (data / "pending").mkdir(mode=0o700, parents=True, exist_ok=True)
    state = replay(data, deck)
    control = next((name for name, phrase in CONTROLS.items()
                    if len(prompt) <= 60 and phrase.fullmatch(plain(prompt))), None)
    if state["paused"] and control != "resume":
        return None

    own = data / "pending" / hashlib.sha256(str(session).encode()).hexdigest()[:24]
    sessions = read_sessions(own.parent, deck, now)
    mine = sessions.get(own.name, {"question": None, "shown": {}})
    question, shown = mine["question"], mine["shown"]
    kind = question and question["kind"]
    line = prompt.split("\n", 1)[0] if len(prompt.split("\n", 1)[0]) <= ANSWER_LIMIT else ""
    seen = {}
    for pending in sessions.values():
        for name, at in pending["shown"].items():
            seen[name] = max(at, seen.get(name, 0.0))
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

    if control == "pause":
        record(paused=True)
        return context("Inglês pausado. Para voltar, escreva: ligar inglês.", None)
    if control in ("resume", "status"):
        if state["paused"]:
            record(paused=False)
        lead = "Inglês ligado." if control == "resume" else status(state, deck, seen, today)
        upcoming = question if kind in ("level", "placement") else None   # looking at the progress ignores nothing
    elif control:
        moved = move(-1 if control == "easier" else 1)
        if state["level"] is None:
            record(level=deck["levels"][0])
        lead = (f"Nível agora: {state['level']}." if moved else
                f"Nível {state['level']}: já é o mais {'fácil' if control == 'easier' else 'difícil'}.")
    elif kind == "level":
        said = re.sub(r"^(?:(?:o )?(?:meu )?nivel(?: e)?|sou|do) ", "", plain(line))
        claims = {**{plain(level): level for level in deck["levels"]}, plain(UNSURE): deck["levels"][0]}
        if said in claims:
            record(level=claims[said])
            if said == plain(deck["levels"][0]):   # nothing below it to correct to
                lead = f"Nível {state['level']} anotado. Vamos do começo."
            else:
                lead = f"Nível {state['level']} anotado. Agora {PLACEMENT_LENGTH} perguntas curtas para conferir."
                top = deck["levels"][-1] if said == plain(UNSURE) else state["level"]
                upcoming = {"kind": "placement", "ignored": 0, "claimed": state["level"], "top": top, "answers": []}
    elif kind == "placement":
        item, _ = placement(deck, question["claimed"], question["top"], question["answers"])
        right = False if plain(line) == plain(UNSURE) else grade(line, item, "recognize", deck)
        if right is None:
            question = {**question, "ignored": question["ignored"] + 1}
        else:
            question = {**question, "ignored": 0, "answers": question["answers"] + [right]}
            lead = verdict(item, "recognize", right)
        if len(question["answers"]) < PLACEMENT_LENGTH and question["ignored"] < IGNORED_LIMIT:
            upcoming = question
        else:
            _, level = placement(deck, question["claimed"], question["top"], question["answers"])
            if level != state["level"]:
                record(level=level)
            lead = f"{lead}\nSeu nível: {level}." if lead else None
    elif kind == "item":
        item, step = deck["by_id"][question["item"]], question["step"]
        right = grade(line, item, step, deck)
        if right is not None:
            was_learned = progress_of(state, item)["due"]
            record(item=item["id"], step=step, result="right" if right else "wrong")
            lead = verdict(item, step, right)
            progress = progress_of(state, item)
            complete = all(progress_of(state, other)["due"] for other in deck["items"]
                           if other["level"] == state["level"])
            finished = item["level"] == state["level"] and progress["due"] and not was_learned
            if right and complete and (finished or state["streak"] >= STREAK):
                lead += f"\nNível novo: {state['level']}." if move(1) else ""
            elif not right and state["streak"] <= -STREAK and move(-1):
                lead += f"\nVamos com frases mais fáceis, nível {state['level']}."
            elif not right:
                lead += "\nTente de novo."
                upcoming = item_question(state, item, retry=True)

    if upcoming is None and state["level"] is None:
        ignored = sum(p["question"]["ignored"] + 1 for p in sessions.values() if p["question"]["kind"] == "level")
        if ignored >= IGNORED_LIMIT:
            record(level=deck["levels"][0])
        else:
            upcoming = {"kind": "level", "ignored": question["ignored"] + 1 if kind == "level" else 0}
    if upcoming is None:
        upcoming = pick(state, deck, seen, question["item"] if kind == "item" else None, today)
    if upcoming["kind"] == "item":
        shown = {**shown, upcoming["item"]: now.timestamp()}
    write_pending(own, upcoming, shown, now)
    return context(lead, render(upcoming, deck))


# --- self-test ------------------------------------------------------------------------------------------------

# Short prompts about the work. An exercise that reads one of them as an answer could cost the learner a request,
# so a deck whose answer, option or sentence is one of them (or close to it) fails.
WORK_PROMPTS = """\
ok|okay|sim|não|s|n|yes|no|y|a|b|1|2|3|opção 2|a primeira|as duas|continua|continue|segue|pode|pode fazer
pode sim|sim, por favor|não, obrigado|não, obrigada|pode seguir|faz|faz isso|faz aí|manda ver|vai|bora|isso|isso mesmo|certo|beleza|perfeito|ficou bom
commit|commita|commit e push|push|merge|faz o merge|deploy|build|roda|roda os testes|roda de novo|roda o teste
testa aí|tenta de novo|para|próximo|por quê?|como assim?|e agora?|explica melhor|deu erro|não funcionou
corrige|corrige o erro|arruma isso|abre o arquivo|abre o pr|abre a issue|cria uma branch
cria o arquivo de teste|atualiza o readme|me mostra o diff|mostra o arquivo|qual é o erro?|o que falta?
onde está o arquivo?|reverte|apaga isso|lê a issue 314|revisa o código|muda o nome da função|não mexe nisso
usa a opção mais simples|eu prefiro a segunda|eu quero ver o log|eu moro em São Paulo|São Paulo|go ahead|next
stop|run it|run the tests|run tests|fix it|fix the tests|fix the bug|fix the error|try again|do it
commit and push|open the pr|merge it|looks good|why?|show me the diff|add a test|undo|retry|review|lgtm
npm test|git status|update the readme|check the logs|explain this function|what changed?|deploy to production
create a new branch|delete the old file|TypeError: x is not a function|README.md|src/app.ts
https://example.com|""".replace("\n", "|").split("|")


def answer_to(question: dict, deck: dict, slot: str = "Curitiba") -> str:
    """A right answer to any exercise."""
    if question["kind"] == "level":
        return deck["levels"][0]
    if question["kind"] == "placement":
        return placement(deck, question["claimed"], question["top"], question["answers"])[0]["recognize"]["answer"]
    part = deck["by_id"][question["item"]][question["step"]]
    return {"recognize": part.get("answer"), "swap": part.get("answers", [""])[0], "build": part.get("answers", [""])[0],
            "use": part.get("pattern", "").replace("{slot}", slot)}[question["step"]]


def deck_problems(deck: dict) -> dict:
    """What is wrong with a deck: {check: [ids]}."""
    found = {name: [] for name in ("ids are unique", "levels are known, easiest first", "the recognize answer is one option",
                                   "the swap answer rebuilds the sentence", "the build answers grade as right",
                                   "the use pattern matches the sentence", "a block never shows an untaught word",
                                   "no work prompt reads as an answer")}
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
             and all(grade(answer, item, "swap", deck) for answer in swap["answers"]))
        need("the build answers grade as right", sentence in map(plain, item["build"]["answers"])
             and all(grade(answer, item, "build", deck) for answer in item["build"]["answers"]))
        english = [item["sentence"], swap["prompt"], swap["answers"][0]]   # the other accepted answers are never shown
        english += recognize["options"]
        if "use" in item:
            single = item["use"]["pattern"].count("{slot}") == 1
            need("the use pattern matches the sentence", single and grade(item["sentence"], item, "use", deck))
            english.append(item["use"]["pattern"].replace("{slot}", " "))
        unknown = {word for text in english for word in plain(text).split()} - known
        need("a block never shows an untaught word", not unknown, f" {sorted(unknown)}")
        for step in steps_of(item):
            read = [text for text in WORK_PROMPTS if grade(text, item, step, deck) is not None]
            need("no work prompt reads as an answer", not read, f"/{step} {read}")
    return found


def selftest() -> int:
    import shutil
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    os.umask(0o077)
    failed, count, sizes = [], 0, []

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
            """One learner: a data directory and a clock, with any number of sessions."""
            made = 0

            def __init__(self, level=None, deck_path=toy_path):
                Learner.made += 1
                self.root, self.now, self.path = tmp / f"data-{Learner.made}", start, deck_path
                self.data, self.deck = self.root / "english-coach", load_deck(deck_path)
                if level:
                    self.say("oi"), self.event(level=level), self.say("vamos trabalhar")

            def event(self, **event):
                append(self.data, self.now, **event)

            def say(self, prompt, session="s1", env=None, **extra):
                self.now += timedelta(seconds=1)
                got = evaluate({"session_id": session, "prompt": prompt, **extra},
                               {"CLAUDE_PLUGIN_DATA": str(self.root), **(env or {})}, self.now, self.path)
                text = got["hookSpecificOutput"]["additionalContext"] if got else ""
                sizes.append((len(text), text))
                return text

            def pending(self, session="s1"):
                name = hashlib.sha256(session.encode()).hexdigest()[:24]
                found = read_pending(self.data / "pending" / name, self.deck)
                return found and found["question"]

            def right(self, session="s1", slot="Curitiba"):
                return self.say(answer_to(self.pending(session), self.deck, slot), session)

            def until(self, done):
                """Answers right until `done` holds for the pending exercise."""
                for _ in range(400):
                    if done(self.pending()):
                        return self.pending()
                    self.right()
                raise AssertionError("never got there")

            def state(self):
                return replay(self.data, self.deck)

            def files(self):
                return {str(path): path.read_bytes() for path in sorted(self.root.rglob("*")) if path.is_file()}

            def events(self):
                path = self.data / "events.jsonl"
                return path.read_text(encoding="utf-8").splitlines() if path.exists() else []

        def is_at(item, step):
            return lambda question: (question.get("item"), question.get("step")) == (item, step)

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
                ("a block never shows an untaught word", "recognize", {"ask": "", "options": ["um gato", "see"], "answer": "um gato"}),
                ("the use pattern matches the sentence", "use", {"ask": "", "pattern": "I am {slot}"}),
                ("a block never shows an untaught word", "recognize",
                 {"ask": "", "options": ["cat", "one"], "answer": "cat"}),
                ("no work prompt reads as an answer", "recognize", {"ask": "", "options": ["sim", "a"], "answer": "a"})):
            broken = json.loads(toy_path.read_text(encoding="utf-8"))
            broken["items"][1][key] = value
            (tmp / "broken.json").write_text(json.dumps(broken), encoding="utf-8")
            check(f"the check finds a broken deck: {name} ({key} {value!r})",
                  deck_problems(load_deck(tmp / "broken.json"))[name])

        learner, met, most = Learner("zero", DECK), set(), 0
        for _ in range(len(shipped["items"]) * 12):
            question = learner.pending()
            if question["item"] not in met and question["step"] != "recognize":
                break
            met.add(question["item"])
            most = max(most, len(choices(learner.state(), shipped, start.date())[0]))
            learner.right()
        check(f"a learner who always answers right learns all {len(shipped['items'])} items, each from recognize",
              met == set(shipped["by_id"]) and all(p["due"] for p in learner.state()["items"].values()))
        check(f"never more than {OPEN_LIMIT} open items", 0 < most <= OPEN_LIMIT)
        check("with everything learned, the block repeats a learned item",
              learner.pending()["item"] in shipped["by_id"] and learner.pending()["step"] != "recognize")
        hidden = []
        for item in shipped["items"]:   # the largest text: a retry, after a wrong answer
            for step in steps_of(item):
                question = {"kind": "item", "item": item["id"], "step": step, "retry": True}
                text = context(verdict(item, step, False) + "\nTente de novo.",
                               render(question, shipped))["hookSpecificOutput"]["additionalContext"]
                sizes.append((len(text), text))
                if plain(item["sentence"]) not in plain(render(question, shipped)):
                    hidden.append(f"{item['id']}/{step}")
        check(f"a retry always shows the model {hidden or ''}", not hidden)
        quiet = max(len(context(None, render({"kind": "item", "item": item["id"], "step": step}, shipped))
                        ["hookSpecificOutput"]["additionalContext"]) for item in shipped["items"] for step in steps_of(item))

        print("steps and reviews")
        learner = Learner()
        learner.event(level="zero") if learner.say("oi") else None
        check("a new item starts at recognize, with its meaning",
              "I see = eu vejo" in learner.say("oi") and learner.pending()["step"] == "recognize")
        learner = Learner("zero")
        for step, following in (("recognize", "swap"), ("swap", "build"), ("build", "use")):
            learner.until(is_at("see", step))
            got = learner.right()
            check(f"right at {step} goes to {following}",
                  "✅" in got and learner.state()["items"]["see"]["step"] == following)
        learner.until(is_at("see", "use"))
        day = learner.right() and learner.now.date()
        check("right at the last step: learned, back tomorrow",
              learner.state()["items"]["see"]["due"] == day + timedelta(days=1))
        check("learning one opens the next", "cow" in [i["id"] for i in choices(learner.state(), toy, day)[0]])
        learner = Learner("zero")
        learner.until(is_at("cat", "swap"))
        got = learner.say("dog")
        check("wrong: the model, an invitation, and the same step at once",
              "I see a cat. = Eu vejo um gato." in got and "Tente de novo" in got and "Modelo: I see a cat." in got
              and is_at("cat", "swap")(learner.pending()))
        check("after the invitation is ignored, another item has its turn",
              learner.say("roda os testes") and learner.pending()["item"] != "cat")
        check("a new session of the learner goes on from there",
              learner.state()["items"]["cat"]["step"] == "swap" and learner.say("oi", "s2")
              and learner.pending("s2")["item"] != learner.pending()["item"])

        steps, progress, day = steps_of(toy["items"][0]), new_progress(["recognize", "use"]), start
        advance(progress, ["recognize", "use"], "recognize", True, day)
        waits = []
        for _ in range(8):
            advance(progress, ["recognize", "use"], "use", True, day)
            waits.append((progress["due"] - day.date()).days)
            advance(progress, ["recognize", "use"], "use", True, day)   # again on the same day: no extra growth
            day += timedelta(days=waits[-1])
        check(f"the review intervals are {waits}", waits == [1, 3, 7, 14, 30, 60, 60, 60])
        learner = Learner("zero")
        learner.until(lambda _: learner.state()["items"].get("see", {}).get("due"))
        learner.now += timedelta(days=1)
        check("a due item comes back at its last step", learner.until(lambda q: q["item"] == "see")["step"] == steps[-1])
        learner.say("I seeing Curitiba")
        progress = learner.state()["items"]["see"]
        check("wrong in a review: learning again, interval reset",
              progress["due"] is None and progress["reviews"] == 0 and progress["step"] == steps[-1])
        learner = Learner("zero")
        items = [learner.say("continua") and learner.pending()["item"] for _ in range(6)]
        check("ignoring rotates through the three open items and records nothing",
              set(items[:3]) == set(items[3:]) == {"see", "cat", "dog"} and len(learner.events()) == 1)

        learner = Learner()
        for session in ("s1", "s1", "s1", "s2", "s3", "s1"):
            first = learner.pending("s1")
            learner.say("continua", session)
        check("an item ignored in one session is not asked again there while others are open",
              first["item"] != learner.pending("s1")["item"])
        learner = Learner("zero")
        for step, result in (("recognize", "right"), ("swap", "right"), ("recognize", "right"), ("recognize", "wrong")):
            learner.event(item="see", step=step, result=result)
        check("an old block answered in another session moves nothing back", learner.state()["items"]["see"]["step"] == "build")
        for step in ("build", "use"):
            learner.event(item="see", step=step, result="right")
        learner.event(level="A1"), learner.event(item="see", step="use", result="wrong")
        check("a lower item missed in a review is open again, the others are not",
              [item["id"] for item in choices(learner.state(), toy, start.date())[0]] == ["see", "am", "bird"])

        print("what counts as an answer")
        for step, text, expected in (
                ("recognize", "See.", True), ("recognize", " “see” ", True), ("recognize", "cat", False), ("recognize", "cow", None),
                ("swap", "cat", True), ("swap", "A cat!", True), ("swap", "I see a cat", True), ("swap", "dog", False),
                ("swap", "a dog", False), ("swap", "I see a dog", False), ("swap", "gato", None), ("swap", "see", False),
                ("swap", "test", None), ("swap", "a test", False), ("build", "run a test", None), ("build", "do I see a cat", None),
                ("build", "see I a cat?", None),
                ("build", "i see a cat", True), ("build", "I sea a cat", False), ("build", "a cat I see", False),
                ("build", "I see cat", False), ("build", "eu vejo um gato", None), ("build", "vejo o gato no log", None)):
            check(f"{step}: {text!r} -> {expected}", grade(text, toy["by_id"]["cat"], step, toy) is expected)
        for text, expected in (("I'm Bia", True), ("i am Bia Souza", True), ("I’m Bia", True), ("im bia", True), ("I'm", False),
                               ("am I Bia", False), ("eu sou a Bia", None), ("I'm ___", False)):
            check(f"use: {text!r} -> {expected}", grade(text, toy["by_id"]["am"], "use", toy) is expected)
        for left, right in (("I'm", "I am"), ("don’t", "do not"), ("dont", "do not"), ("It's", "it is"), ("what's", "what is"),
                            ("can't", "cannot"), ("won't", "will not"), ("we're", "we are"), ("I've", "i have"),
                            ("São  Paulo.", "sao paulo")):
            check(f"{left!r} equals {right!r}", plain(left) == plain(right))
        check("a proper name in common does not make an attempt",
              not resembles("em nova york city".split(), "in nova york city".split(), {"proper": {"nova", "york", "city"}}))
        check("'its' and 'well' are not contractions", (plain("its"), plain("well")) == ("its", "well"))
        learner = Learner("zero")
        for text in WORK_PROMPTS:
            learner.say(text)
        check(f"{len(WORK_PROMPTS)} work prompts in a row record nothing", len(learner.events()) == 1)
        learner = Learner("zero")
        got = learner.say(answer_to(learner.pending(), toy) + "\nroda os testes\ne abre o PR")
        check("answer in the first line, work in the rest: graded, and the work goes on",
              "✅" in got and "If the prompt asks nothing else" in got and len(learner.events()) == 2)
        learner.say("roda os testes\n" + answer_to(learner.pending(), toy))
        check("an answer after the work request is not read", len(learner.events()) == 2)

        print("level and control phrases")
        learner = Learner()
        got = learner.say("corrige o bug")
        check("first contact asks the level", "zero · A1 · A2 · B1 · não sei" in got and not learner.events())
        check("ignored twice, it starts at zero",
              "não sei" in learner.say("roda os testes") and "I see = eu vejo" in learner.say("commit")
              and learner.state()["level"] == "zero")
        learner = Learner()
        learner.say("oi", "a"), learner.say("oi", "b")
        check("ignored once in each of two sessions, it starts at zero in the third",
              learner.say("oi", "c") and learner.state()["level"] == "zero")
        for claim, answers, expected in (
                ("A1", "RWRW", "zero"), ("A1", "RRRR", "A1"), ("não sei", "RRRR", "B1"), ("B1", "WWWW", "zero"),
                ("B1", "RRRR", "B1"), ("não sei", "RWRW", "zero"), ("Nível A2", "WRWR", "A1"), ("b1", "WRWR", "A2")):
            learner = Learner()
            learner.say("oi")
            got = learner.say(claim)
            asked = "Teste de nível, 1 de 4" in got
            for answer in answers:
                got = learner.right() if answer == "R" else learner.say("não sei")
            check(f"placement: says {claim}, answers {answers}, gets {expected}",
                  asked and f"Seu nível: {expected}." in got and learner.state()["level"] == expected
                  and learner.pending()["kind"] == "item")
        learner = Learner()
        learner.say("oi")
        got = learner.say("zero")
        check("who says zero starts at zero, with no test", "Teste de nível" not in got and learner.state()["level"] == "zero"
              and learner.pending()["kind"] == "item")
        learner = Learner()
        learner.say("oi"), learner.say("A2"), learner.say("oi"), learner.say("oi")
        check("placement ignored twice keeps the level the learner said",
              learner.pending()["kind"] == "item" and learner.state()["level"] == "A2")
        learner = Learner("A1")
        check("a lower level counts as known", learner.pending()["item"] == "am")
        check("'mais difícil' acts at once", "Nível agora: A2." in learner.say("Mais difícil!")
              and learner.pending()["item"] == "fox")
        learner.say("mais fácil")
        check("'mais fácil' acts at once", "Nível agora: zero." in learner.say("mais facil") and learner.pending()["item"] == "see")
        check("there is nothing easier than the first level",
              "já é o mais fácil" in learner.say("inglês mais fácil") and learner.state()["level"] == "zero")
        for phrase in ("como estou indo no inglês", "Como estou indo?", "como eu tô indo no inglês?"):
            check(f"status: {phrase}", re.search(r"nível zero\. Aprendidos: 0\. Aprendendo: \d\. Para rever hoje: 0\.",
                                                 learner.say(phrase)))
        for pause, resume in (("pausar inglês", "ligar inglês"), ("Pausar o inglês.", "ligar o ingles"),
                              ("inglês: pausar", "inglês: ligar"), ("pausar", "Ligar Inglês!")):
            learner.say("oi")
            got, before = learner.say(pause), learner.files()
            check(f"{pause!r} stops at once, in every session, until {resume!r}",
                  "pausado" in got and TITLE not in got and not learner.say("oi") and not learner.say("a", "new")
                  and not learner.say("como estou indo?") and learner.files() == before
                  and "ligado" in learner.say(resume, "new") and TITLE in learner.say("oi"))
        before = len(learner.events())
        for text in ("pausar o deploy", "qual é o mais fácil?", "mais fácil\nde manter", "ligar o servidor", "como estou?"):
            learner.say(text)
        check("a longer prompt with those words is not a control phrase", len(learner.events()) == before)
        learner = Learner("A1")
        for _ in range(STREAK):
            learner.until(lambda q: q["step"] == "recognize") if learner.pending()["step"] != "recognize" else None
            item = toy["by_id"][learner.pending()["item"]]["recognize"]
            got = learner.say(next(option for option in item["options"] if option != item["answer"]))
        check(f"{STREAK} wrong in a row go one level down",
              learner.state()["level"] == "zero" and "nível zero" in got and learner.pending()["item"] == "see")
        learner = Learner("zero")
        learner.until(lambda _: learner.state()["level"] != "zero")
        check("every item of the level learned: one level up", learner.state()["level"] == "A1"
              and learner.pending()["item"] == "am" and len(learner.state()["items"]) == 5)
        learner.say("mais fácil"), learner.right()
        stayed = learner.state()["level"]
        for _ in range(STREAK - 1):
            learner.right()
        check(f"back on a learned level, it takes {STREAK} right in a row to leave",
              (stayed, learner.state()["level"]) == ("zero", "A1"))

        print("silence")
        learner = Learner("zero")
        learner.say("oi")
        answer, before = answer_to(learner.pending(), toy), learner.files()
        notice = "<task-notification>\n<summary>done</summary>"
        block = "<system-reminder>\nnote\n</system-reminder>\n"
        for name, prompt, extra in (
                ("unattended session", answer, {"env": {"CLAUDE_CODE_SESSION_ATTENDED": "0"}}),
                ("subagent", answer, {"agent_id": "x"}), ("slash command", "/compact", {}),
                ("plugin command", "/ai-skills-workflow:backlog uma ideia", {}), ("task notice", "\n " + notice, {}),
                ("system notification", "[SYSTEM NOTIFICATION - NOT USER INPUT]\nx", {}),
                ("another session", "Another Claude session sent a message:\n<agent-message>", {}),
                ("a notice after another closed tag", "<tools-used>Write</tools-used>\n[SYSTEM NOTIFICATION", {}),
                ("a notice in a bare reminder", "<system-reminder>\nAnother Claude session sent a message:", {}),
                ("notice after reminder blocks", block + block + notice, {}),
                ("notice after an open reminder with attributes", '<system-reminder id="a1">\n' + notice, {}),
                ("no prompt", None, {}), ("no session", answer, {"session": ""})):
            check(f"silent: {name}", learner.say(prompt, **extra) == "" and learner.files() == before)
        check("silent without CLAUDE_PLUGIN_DATA", evaluate({"session_id": "s", "prompt": "oi"}, {}, start, toy_path) is None)
        for name, prompt, extra in (
                ("a prompt that carries a reminder", block + "roda os testes", {}),
                ("a quoted notice", "corrige isto: " + notice, {}), ("a path", "/tmp/app/x.py deu erro", {}),
                ("an attended session", "oi", {"env": {"CLAUDE_CODE_SESSION_ATTENDED": "1"}}), ("an empty prompt", "", {}),
                ("a reminder between the prompt and a notice", block + "oi " + block + notice, {})):
            check(f"not silent: {name}", TITLE in learner.say(prompt, **extra))
        check("an answer after a reminder block is read", "✅" in learner.say(block + answer_to(learner.pending(), toy)))

        print("damage, privacy and two sessions")
        learner = Learner("zero")
        learner.right()
        with open(learner.data / "events.jsonl", "a", encoding="utf-8") as stream:
            stream.write('[]\n3\n{"at": "x"}\n{"at": "2026-01-05T12:00:00", "item": ["see"], "step": 1, "result": "right"}\n'
                         '{"at": "2026-01-05T12:00:00", "level": {}}\n\x00\n{"at": "2026-01-05T1')
        learner.right()
        check("broken event lines are dropped alone",
              [learner.state()["items"][name]["step"] for name in ("see", "cat")] == ["swap", "swap"])
        path = learner.data / "pending" / hashlib.sha256(b"s1").hexdigest()[:24]
        for broken in (b"", b"{", b"[]", b"\xff\xfe", b'{"question": 3, "shown": {}}', b'{"question": null, "shown": null}',
                       b'{"question": {"kind": "item", "ignored": 0, "item": "gone", "step": "swap"}, "shown": {}}',
                       b'{"question": {"kind": "item", "ignored": 0, "item": ["see"], "step": "swap"}, "shown": {}}'):
            path.write_bytes(broken)
            check(f"a broken pending file starts a new block: {broken[:60]!r}",
                  TITLE in learner.say("a") and learner.pending()["kind"] == "item")
        learner.say("oi", "old")
        learner.now += timedelta(days=PENDING_DAYS + 1)
        learner.say("oi")
        check("a session without prompts for days loses its pending file", learner.pending("old") is None
              and len(list(path.parent.iterdir())) == 1)

        learner = Learner()
        secret, slot, session = "segredo-7f3a", "Zanzibarra", "raw-session-9c1e"
        learner.say(secret, session), learner.say("zero", session)
        for turn in range(120):
            learner.right(session, slot) if turn % 3 else learner.say(f"{secret} roda os testes\n{slot}", session)
        written = " ".join(learner.files()) + " ".join(map(repr, learner.files().values()))
        check("no prompt text, slot or session id in any file or name, after a full run", len(learner.events()) > 60
              and not any(word.lower() in written.lower() for word in (secret, slot, session)))
        modes = {(path.is_dir(), path.stat().st_mode & 0o777) for path in learner.root.rglob("*")}
        check("files are 0600 and directories 0700", modes == {(True, 0o700), (False, 0o600)})

        def real(root, raw, entry=script, **env):
            clean = {name: value for name, value in os.environ.items() if not name.startswith("CLAUDE")}
            data = {"CLAUDE_PLUGIN_DATA": str(root)} if root else {}
            return subprocess.run([sys.executable, str(entry)], input=raw, capture_output=True, text=True,
                                  encoding="utf-8", check=False, env={**clean, **data, **env})

        def ask(root, session, prompt, **options):
            got = real(root, json.dumps({"session_id": session, "prompt": prompt}), **options)
            return got.stdout and json.loads(got.stdout)["hookSpecificOutput"]["additionalContext"]

        check("the real entry point asks, places and teaches with the shipped deck",
              "não sei" in ask(tmp / "real", "r", "oi", entry=__file__)
              and "Teste de nível" in ask(tmp / "real", "r", "A1", entry=__file__))
        check("the real entry point obeys the environment",
              ask(tmp / "real", "r", "oi", CLAUDE_CODE_SESSION_ATTENDED="0") == "" and ask(None, "r", "oi") == "")
        learner = Learner("zero")
        names = [f"parallel-{number}" for number in range(6)]

        def work(session):
            good = 0
            ask(learner.root, session, "oi")
            for _ in range(6):
                good += "✅" in ask(learner.root, session, answer_to(learner.pending(session), toy))
            return good

        with ThreadPoolExecutor(len(names)) as pool:
            results = list(pool.map(work, names))
        check(f"{len(names)} sessions at once: every answer graded and written whole",
              results == [6] * len(names) and sum('"item"' in json.dumps(json.loads(line)) for line in learner.events()) == 36)
        (tmp / "empty").mkdir()
        lone = Path(shutil.copy(__file__, tmp / "empty"))
        for name, raw, entry in (("missing deck", '{"session_id": "s", "prompt": "oi"}', lone), ("not JSON", "{bad", script),
                                 ("a list", "[]", script), ("a session id that does not encode",
                                                            '{"session_id": "\\udc00", "prompt": "oi"}', script)):
            got = real(tmp / "failure", raw, entry)
            check(f"a failure never costs the prompt: {name}", (got.returncode, got.stdout) == (0, ""))
        check("an internal error is told on stderr", "english-coach" in real(tmp / "failure", raw, entry).stderr)

    largest = max(sizes)
    print(f"\nlargest additionalContext: {largest[0]} characters, after an answer; {quiet} with the block alone")
    if failed:
        print("selftest FAILED: " + "; ".join(failed))
        return 1
    print(f"selftest OK: {count} checks")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if args == ["--selftest"]:
        return selftest()
    if args:
        print(f"usage: {sys.argv[0]} [--selftest]", file=sys.stderr)
        return 2
    os.umask(0o077)
    try:
        payload = json.loads(sys.stdin.buffer.read())
        result = evaluate(payload, dict(os.environ), datetime.now().astimezone()) if isinstance(payload, dict) else None
    except Exception as error:  # an exercise must never cost the prompt it rides on
        print(f"english-coach: {error!r}", file=sys.stderr)
        return 0
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
