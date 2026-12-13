---
name: english-coach
description: >-
  Short English practice in a card above the prompt, outside the conversation, for someone who works
  in Portuguese and is learning English from zero: one chunk tied to its meaning and one optional
  question, answered by a press or by typing, graded and recorded by a script and never by the
  model. Use when the user says "me ensina inglês enquanto trabalho", "quero praticar inglês aqui",
  "english coach", "practice English while I work", "teach me English as we go", or asks how the
  English card works, how to pause it, change its level or remove it: "pausar inglês", "inglês mais
  fácil", "onde fica meu progresso no inglês". Do NOT use for translating a text, for the language of
  code, commits or docs (that is `code-locale`), or for reviewing or correcting someone's English
  writing.
metadata:
  author: solvelab
  version: 1.0.0
  category: learning
license: MIT
compatibility: >-
  The card needs Claude Code 2.1.345 with the `ai-skills-learning` plugin and python3, because a
  plugin draws it. In any other tool, or in the full `ai-skills` bundle, the skill only explains
  what the card is.
---

# english-coach — one small English chunk in a card beside the work

> **Verified against**: `Claude Code 2.1.345`, the version the desktop app runs. Probed on
> 2026-12-12: a prototype of the card was drawn above the prompt in a WSL session of the app and its
> level question was answered there; `claude plugin test` passed on the published plugin; the
> script's `--selftest` passed. `$.process.hookEnv`, which the card calls, does not exist in 2.1.318,
> so no card appears there. Not probed: another surface (terminal, VS Code, mobile), versions
> between the two, dictation into the card's text field.

## What it does

The `ai-skills-learning` plugin draws a card above the prompt. The learner presses an option or types,
and the card shows the verdict and the next question. `references/english-coach.py` picks the item
from `references/deck.json`, writes the question, grades the answer and records the result.

**Nothing of it enters the conversation.** The assistant does not receive the question, the answer or
the verdict, so the practice takes no context and starts no turn. The assistant therefore never asks
an exercise, never grades one and never comments on the card, and it puts no English practice in a
reply, a commit, a pull request, an issue, a document or code. The language of those is `code-locale`.

## The card

```text
Inglês de hoje · nível zero · aprendidos: 0 · para rever: 0

hello = olá
Olá, Ana.
Hello, Ana.

Como se diz "olá" em inglês?

[thank you] [hello] [excuse me]
[ou escreva______] [enviar] [pular] [opções]
```

| Control | Effect |
|---|---|
| an option, or the text field | answers |
| `pular` | the card leaves until the next request, with another question; nothing is recorded |
| `opções` → `mais fácil` / `mais difícil` | one level down or up, at once |
| `opções` → `pausar inglês` | in every session only one line with `ligar` is left |

The learner always answers in English, from the first step on. Answering is optional, and the work never
waits for it.

## The four steps

An item starts by recognition, then moves one step on each right answer: `recognize`, `swap`,
`build`, `use`. A wrong answer shows the model sentence and asks again. A learned item returns for
review after 1, 3, 7, 14, 30 and 60 days. The first step is recognition, and that is the only claim
about learning made here.

## Level and placement

The first card asks the level (`zero`, `A1`, `A2`, `B1`, or "não sei"). Who says "zero" starts there, with
no test. Otherwise four short questions confirm the level or lower it, never above what the learner
said; only "não sei" can climb. The level rises when every item of it is learned and falls after four
wrong answers in a row.

## Switching it on and off

The card belongs to the `learning` group only: the full `ai-skills` bundle ships this skill without
it. Install the plugin where it should run:

```bash
claude plugin install ai-skills-learning@ai-skills --scope user
```

`--scope` takes `user`, `project` or `local`. To switch it off in one project while it stays on for
the user, run `claude plugin disable ai-skills-learning@ai-skills --scope local` there, or set
`"ai-skills-learning@ai-skills": false` under `enabledPlugins` in that project's settings. A session
that was already open picks the change up with `/reload-plugins`.

## Where the progress lives

In `$CLAUDE_PLUGIN_DATA/english-coach/events.jsonl`, the plugin's data folder, so it is the same for
every project and survives plugin updates. It holds one short line per result, level change or pause,
appended and replayed on each run; a line that does not parse is dropped alone. What the learner types
is never kept. To start over, delete that file. Uninstalling the plugin deletes its data folder unless
`claude plugin uninstall` gets `--keep-data`.

## What it does not cover

- **Another right way to say it.** Only the answers the deck lists are right.
- **The quality of the English.** The self-test checks the shape and the words of the deck; a person
  checks its content.
- **An unattended session the harness does not mark.** The card stays away when
  `CLAUDE_CODE_SESSION_ATTENDED` is `0`, a variable no documentation read describes.
- **A failure of the script.** The card stays as it was, with one line in the debug log.
