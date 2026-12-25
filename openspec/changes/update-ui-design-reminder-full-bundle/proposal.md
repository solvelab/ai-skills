## Why

The `ui-design` reminder recognises one plugin, `ai-skills-frontend`. The full bundle `ai-skills` ships the
same skill, so a person who installed it gets no reminder and no sign that the hook is off (issue #458).

## What Changes

- The hook recognises the two plugins that ship the skill, each decided by its own most local setting.
- With the full bundle alone, the reminder names `ai-skills:ui-design`.
- With both on, one reminder, naming `ai-skills-frontend:ui-design`.

## Capabilities

### New Capabilities

### Modified Capabilities

- `skills-catalog`: which installations count as having the skill, and by which name the reminder calls it.

## Impact

`claude/global/hooks/ui-design-reminder.py` and `docs/en/OPERATIONS.md`. The `ui-design` skill and the
composition of the catalog do not change.
