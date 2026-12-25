## Context

`skill_name` walks the three settings files and stops at the first that names `ai-skills-frontend`.

## Goals / Non-Goals

**Goals:** the reminder works with either plugin, with a name that loads in that installation.

**Non-Goals:** the other limits the hook declares; denying a write.

## Decisions

- **One decision per plugin.** A single walk over both names would let a plugin turned off in the project hide
  the other one, or let a less local file bring it back.
- **`ai-skills-frontend` wins when both are on.** Either name loads; this one keeps today's installations
  unchanged.
- **A tuple of two names, not a read of the marketplace.** The hook runs in other projects, where the catalog's
  `marketplace.json` is not at hand.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| none | none | the change touches no cross-cutting rule |

## Risks / Trade-offs

- [A third plugin ships the skill] → the tuple has to grow; the two that ship it today are listed.
