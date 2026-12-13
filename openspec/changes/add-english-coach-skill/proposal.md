## Why

Someone starting English from zero, who works all day in the assistant in Portuguese, gets no contact
with English there, and a whole answer in English would only have its translation read. Nothing in the
catalog covers this (issue #314).

## What Changes

- New skill `english-coach`: the final reply of a request ends with a short block that teaches one chunk
  tied to its meaning, with a question the learner may answer or ignore.
- New plugin group `learning`, so the practice is installed, scoped and switched off on its own.
- A plugin may carry hooks: `generate.sh` publishes `plugin-hooks/<group>/hooks.json` with the group.
- One hook script picks the item, writes the block, grades the answer and records the progress. The model
  only copies the block.
- `terse-response` gains one line naming the block as an exception.
- The canonical map gains the practice of English in the chat.
- The catalog-locale requirement says that learner-facing data may be in the learner's language.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `skills-catalog`: ADDED the canonical home of the English practice, and plugins that carry hooks;
  MODIFIED "Terse response has a canonical home".
- `skills-authoring`: MODIFIED "Single canonical home per rule" and "English as catalog locale".

## Impact

- Skills: `english-coach` (new), `terse-response` (one line).
- `generate.sh`, `plugin-hooks/learning/hooks.json`, `.claude-plugin/`, generated trees.
- `.github/workflows/ci.yml` (category, self-test), `README.md`.
- `research/execution-routing/results.md` (the row of this issue).
- Nobody receives the practice without installing the new plugin. No published group changes.
