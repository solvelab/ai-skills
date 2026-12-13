## Context

A skill enters the context only when it is invoked, so it cannot promise something "in every reply".
Until now no plugin of the catalog carried a hook: the maintainer's hooks run from the work tree and are
wired by hand. Measured on 2026-12-12 with Claude Code 2.1.318, by a throwaway plugin in a `claude -p`
session on Haiku:

- A plugin's `UserPromptSubmit` and `Stop` hooks run, and `CLAUDE_PLUGIN_DATA` is in their environment.
- `CLAUDE_CODE_SESSION_ATTENDED` is `0` in that session and `1` in an attended one. No documentation that
  was read describes it.
- A `Stop` hook's `systemMessage` reaches the stream as `Stop says: …`, a notice outside the reply.
- A report from a subagent arrives as a prompt and fires `UserPromptSubmit`.
- Plugin hooks run in a WSL session of the desktop app: the `mydaily` plugin does it in the session that
  wrote this design, although the desktop documentation says plugins are not available there.

Measured the same day with Claude Code 2.1.345, the version the desktop app runs, in the WSL session that wrote
this design: a prototype plugin with a hooks module drew a card above the prompt, and the maintainer answered
the level question on it. The terminal's 2.1.318 lacks `$.process.hookEnv`, which the card calls.

## Goals / Non-Goals

**Goals:** one chunk at a time, at the learner's level; nothing of it in the conversation; words already taught plus the new one;
progress that survives sessions and plugin updates; on and off by plugin scope.

**Non-Goals:** stopping the work until the learner answers (#315); voice (#316); other languages; points or
streaks; English in any persisted artifact.

## Decisions

**D1. The practice is a card drawn by the plugin, not text in the reply.** The first version had a
`UserPromptSubmit` hook hand a block that the model copied, and read the answer from the next prompt. The first
real use showed the cost: question and answer mixed with the issue being worked on and stayed in its context,
and the model could still drop the block. The assistant's own question form was the other candidate; its
question and answer are a tool call, so they enter the context too. A `ui.render` hook on `AbovePrompt` draws
outside the conversation, has buttons and a text field, and costs no model token.

**D2. The script decides, the card draws.** `english-coach.py` keeps the deck, the steps, the grading and the
progress, and answers one JSON request with the next card. The module holds no rule of the practice, so the
self-test in CI covers all of it without Claude Code.

**D3. Everything sent on the card is an answer.** The grading no longer guesses whether a prompt about the work
was an attempt, so that code, the control phrases and the check of harness notices are gone. The controls are
buttons.

**D4. The level is asked on the card, not in the plugin's `userConfig`.** The documented storage of
`userConfig` is the user's settings, so it gives nothing per project, and the level changes by itself with
the results. One source is simpler than two. The test never raises the
level the learner stated: the first real use took a learner who said zero to A2, because recognising a
meaning is much easier than writing. Only "não sei" climbs.

**D4b. Every answer is in English.** The first version asked for the Portuguese meaning of a chunk, which
trained the wrong direction. Recognition now chooses among English options.

**D5. Progress is one append-only file of events**, item, step, result and date, replayed on each run. Two
sessions append without overwriting each other. The question on screen lives in the module and goes back to the
script with the answer, so no file per session exists. The file holds nothing the learner typed.

**D6. Unattended sessions are silent when `CLAUDE_CODE_SESSION_ATTENDED` is `0`.** The variable is
undocumented, so its absence means attended: the failure is one script run that nobody sees. Issue #315 needs
a stricter answer and reads this one.

**D7. Hooks live in `plugin-hooks/<group>/`** and call a script the skill already ships, through
the plugin root. The generator refuses hooks for a group that does not exist, before it writes.

**D8. The deck is written for this skill.** Its shape (chunk, gap, accepted sentences, slot) matches no deck
that was read. The maintainer reads it before the merge.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| English practice beside the chat | `english-coach` | new home |

## Risks / Trade-offs

- The module API is new and its versions differ → the skill names the version it was seen on; where the API is
  missing, the card is absent and the work goes on.
- The card takes room above the prompt on every session → skip hides it until the next request, pause leaves one line.
- CI has no Claude Code, so the module's own test runs by hand → the module holds no rule of the practice.
- Only Claude Code draws the card → the skill says so under `compatibility`.
