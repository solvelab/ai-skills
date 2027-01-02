## Context

The generated wrappers contain AGENTS.md. Native discovery consumes directories containing SKILL.md.

## Goals / Non-Goals

Reproduce portable settings without embedding a workstation path or changing other tool installations.

## Decisions

Use clone-local post hooks for refresh. The optional global dispatcher chains through the common Git directory, including in linked worktrees. Refuse a conflicting hooks path. Keep replacements in private backup directories.

## Canonical Home & Cross-Links (MANDATORY)

| Rule | Canonical skill | Action |
|---|---|---|
| Chat style | terse-response | Expand its body at sync time |
| Attribution | conventional-commit | Load the existing attribution hook patterns |

## Risks / Trade-offs

Rendering depends on the source structure. Validate the input before replacing the output. A custom Git hook path can bypass the clone hooks, so document manual refresh.
