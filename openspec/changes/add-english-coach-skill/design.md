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

## Goals / Non-Goals

**Goals:** one chunk per final reply, at the learner's level; words already taught plus the new one;
progress that survives sessions and plugin updates; on and off by plugin scope.

**Non-Goals:** stopping the work until the learner answers (#315); voice (#316); other languages; points or
streaks; English in any persisted artifact.

## Decisions

**D1. The block comes from `UserPromptSubmit`, on every prompt.** The hook has to run there anyway to read
the answer, and it gives each turn its own item. Alternatives: a `SessionStart` text is sent once, names
no item and fades in a long session; an output style names no item either, and a forced one replaces the
style the user chose; a `Stop` `systemMessage` would not depend on the model, but it appears as a notice
outside the reply. So the comparison asked by TR1 is settled by what each one can carry, and the 15-reply
session measures the one chosen.

**D2. The script writes the whole block and the model copies it.** The word limit then holds by
construction and is checked over the whole deck by the self-test, instead of depending on the model.

**D3. The script grades, from a short prompt or the first line of a longer one.** A prompt counts as a
wrong answer only when it looks like an attempt; anything else counts as ignoring. Options are words, with
no numbers or letters, because `2` would collide with a numbered choice about the work.

**D4. The level is asked in the chat, not in the plugin's `userConfig`.** The documented storage of
`userConfig` is the user's settings, so it gives nothing per project, and the level changes by itself with
the results. One source is simpler than two. Ignoring the question starts the learner at zero. The test never raises the
level the learner stated: the first real use took a learner who said zero to A2, because recognising a
meaning is much easier than writing. Only "não sei" climbs.

**D4b. Every answer is in English.** The first version asked for the Portuguese meaning of a chunk, which
trained the wrong direction. Recognition now chooses among English options.

**D5. Progress is one append-only file of events**, item, step, result and date, replayed on each run. Two
sessions append without overwriting each other. The exercise waiting for an answer is one small file per
session, pruned by the script. Neither holds text of the prompt.

**D6. Unattended sessions are silent when `CLAUDE_CODE_SESSION_ATTENDED` is `0`.** The variable is
undocumented, so its absence means attended: the failure is one extra block in an automation, not a
learner with no block. Issue #315 needs a stricter answer and reads this one.

**D7. Hooks live in `plugin-hooks/<group>/hooks.json`** and call a script the skill already ships, through
`${CLAUDE_PLUGIN_ROOT}`. The generator refuses hooks for a group that does not exist, before it writes.

**D8. The deck is written for this skill.** Its shape (chunk, gap, accepted sentences, slot) matches no deck
that was read. The maintainer reads it before the merge.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| English practice in the chat | `english-coach` | new home |
| Shape of a terse reply | `terse-response` | already canonical; one line links to `english-coach` |
| Language of persisted artifacts and identifiers | `code-locale` | link from `english-coach` |

## Risks / Trade-offs

- The model drops or rewrites the block → counted over a session of at least 15 replies.
- A hook text in every prompt costs context → its size is measured and recorded.
- A short prompt about the work is read as an answer → only an attempt at the pending exercise counts, and
  the self-test carries cases of ordinary short prompts.
- The harness renames the variable of D6 → automations get the block; the script states it as a limit.
- Only Claude Code fires the hook → the skill says so under `compatibility`.
