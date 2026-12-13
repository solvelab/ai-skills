---
name: english-coach
description: >-
  Short English practice at the end of the assistant's final reply, for someone who works in
  Portuguese and is learning English from zero: one chunk tied to its meaning, one optional
  question, graded and recorded by a hook script, never by the model. Use when the user says "me
  ensina inglês enquanto trabalho", "quero praticar inglês aqui", "english coach", "practice
  English while I work", "teach me English as we go", or, once it is installed, a control phrase:
  "pausar inglês", "retomar inglês", "inglês mais fácil", "inglês mais difícil", "como estou indo
  no inglês". Also when a reply ends with a block titled "Inglês de hoje" that the assistant has
  to copy. Do NOT use for translating a text, for the language of code, commits or docs (that is
  `code-locale`), or for reviewing or correcting someone's English writing.
metadata:
  author: solvelab
  version: 1.0.0
  category: learning
license: MIT
compatibility: >-
  The block needs Claude Code with the `ai-skills-learning` plugin and python3, because a plugin
  hook produces it. In any other tool, or in the full `ai-skills` bundle, the skill only explains
  what the block is.
---

# english-coach — one small English chunk at the end of the reply

> **Verified against**: `Claude Code 2.1.318`. Probed on 2026-12-12: a plugin's `UserPromptSubmit`
> hook ran in a `claude -p` session with `CLAUDE_PLUGIN_DATA` set; `CLAUDE_CODE_SESSION_ATTENDED`
> was `0` there and `1` in an attended session, and no documentation read describes it; the
> script's `--selftest` passed. Probed the same day on Sonnet at low effort, one session resumed
> over 12 prompts, with the hook told the session was attended: 12 of 12
> replies ended with the block unchanged, and the Python file and the document written in it did not
> carry it. Not probed: a longer session, another model, the terse register, a
> commit, how a chat client renders it.

## What it does

On every prompt a hook script (`references/english-coach.py`) grades the answer to the previous
block, records the result, picks the next item from `references/deck.json` and writes the whole
block. The assistant only copies it. The script chooses, grades and records; the assistant never
invents an item, never judges an answer and never explains the grading.

## What the assistant does with the block

The hook hands the block as extra context. Then:

- Put it at the end of the FINAL reply to that prompt, after the content, copied exactly.
- When the context starts with a verdict line, show that line first, exactly.
- Reply in the user's language; the block stays as written.
- No pressure, praise or guilt: an ignored block costs nothing and gets no comment.

It never goes in a security warning, in the confirmation of an irreversible action, in code, a
commit, a pull request, an issue, a document or a message to someone else. The language of those is
`code-locale`.

## The four steps

An item starts by recognition, then moves one step on each right answer: `recognize`, `swap`,
`build`, `use`. A wrong answer shows the model sentence and brings the item back. A learned item
returns for review after 1, 3, 7, 14, 30 and 60 days. The first step is recognition, and that is the
only claim about learning made here.

```text
🇺🇸 Inglês de hoje
hello = olá

Olá, Ana.
Hello, Ana.

Sua vez: como se diz "olá" em inglês? thank you · hello · excuse me
```

The learner always answers in English, from the first step on. The answer is the first line of the
next prompt. A request about the work is ignored by the grading;
an English sentence very close to the model one can still be taken as an attempt.

## Control phrases

Alone in a prompt, they act in the same turn:

| Say | Effect |
|---|---|
| `pausar inglês`, `parar inglês` | no block until resumed |
| `retomar inglês`, `ligar inglês` | blocks come back |
| `inglês mais fácil` / `mais fácil` | one level down |
| `inglês mais difícil` / `mais difícil` | one level up |
| `como estou indo no inglês` | level, items learned, learning, due |

## Level and placement

The first block asks the level (`zero`, `A1`, `A2`, `B1`, or "não sei"); ignoring it twice starts at zero.
Who says "zero" starts there, with no test. Otherwise four short questions confirm the level or lower
it, never above what the learner said; only "não sei" can climb. The level rises when every item
of it is learned and falls after four wrong answers in a row.

## Switching it on and off

The hook belongs to the `learning` group only: the full `ai-skills` bundle ships this skill without
the hook. Install the plugin where it should run:

```bash
claude plugin install ai-skills-learning@ai-skills --scope user
```

`--scope` takes `user`, `project` or `local`. To switch it off in one project while it stays on for
the user, run `claude plugin disable ai-skills-learning@ai-skills --scope local` there, or set
`"ai-skills-learning@ai-skills": false` under `enabledPlugins` in that project's settings.

## Where the progress lives

In the plugin's data folder (`$CLAUDE_PLUGIN_DATA/english-coach/`), so it is the same for every
project and survives plugin updates:

- `events.jsonl`: one short line per result, level change or pause, appended and replayed on each
  run; a line that does not parse is dropped alone.
- `pending/`: the exercise waiting for an answer, one small file per session, named by a hash of the
  session id and deleted after seven days without a prompt.

No prompt text is kept, nor the learner's own sentence. To start over, delete that folder.
Uninstalling the plugin deletes its data folder unless `claude plugin uninstall` gets `--keep-data`.
Without `CLAUDE_PLUGIN_DATA` the hook does nothing.

## Silence

No block in an unattended session (`CLAUDE_CODE_SESSION_ATTENDED` is `0`), in a subagent, in a slash
command or in a prompt the harness wrote. A failure of the script never stops the work.

## What it does not cover

Whether the model copies the block, an unattended session the harness does not mark, an answer
inside a longer line, and the quality of the English: the script's header (`references/english-coach.py`)
lists each limit.
