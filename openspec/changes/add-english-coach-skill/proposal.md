## Why

Someone starting English from zero, who works all day in the assistant in Portuguese, gets no contact
with English there, and a whole answer in English would only have its translation read. Nothing in the
catalog covers this (issue #314).

## What Changes

- New skill `english-coach`: a card above the prompt teaches one chunk tied to its meaning, with a question the
  learner may answer by a press or by typing, or skip. Nothing of it enters the conversation.
- New plugin group `learning`, so the practice is installed, scoped and switched off on its own.
- A plugin may carry hooks: `generate.sh` publishes `plugin-hooks/<group>/` with the group.
- One script picks the item, writes the question, grades the answer and records the progress. The card only draws
  it; the model takes no part.
- The canonical map gains the practice of English beside the chat.
- The catalog-locale requirement says that learner-facing data may be in the learner's language.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `skills-catalog`: ADDED the canonical home of the English practice, and plugins that carry hooks.
- `skills-authoring`: MODIFIED "Single canonical home per rule" and "English as catalog locale".

## Impact

- Skills: `english-coach` (new).
- `generate.sh`, `plugin-hooks/learning/`, `.claude-plugin/`, generated trees.
- `.github/workflows/ci.yml` (category, self-test), `README.md`.
- `research/execution-routing/results.md` (the row of this issue).
- Nobody receives the practice without installing the new plugin. No published group changes.
