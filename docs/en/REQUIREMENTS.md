# Requirements

What this catalog is for, who uses it, and what it must do.

## Contents

- [Purpose](#purpose)
- [Users and their goals](#users-and-their-goals)
- [Functional requirements](#functional-requirements)
- [Non-functional requirements](#non-functional-requirements)
- [Capabilities and their specifications](#capabilities-and-their-specifications)
- [Out of scope](#out-of-scope)
- [Glossary](#glossary)

## Purpose

Coding assistants repeat the same mistakes on every project because the conventions that prevent them
live in the maintainer's head. This repository keeps those conventions as skills, written once in a
single source and published to Claude Code, OpenAI Codex, Cursor and GitHub Copilot, so every tool
follows the same instructions.

## Users and their goals

| User | Goal | Enters through |
|---|---|---|
| Developer using an AI tool | load the conventions for a task without copying them by hand | [Setup](SETUP.md) |
| Team lead | enable only the coherent set of skills a project needs | the Claude Code plugins in the [README](../../README.md#install) |
| Maintainer | add or change a skill and know a gate refuses a broken one | [Operations](OPERATIONS.md) |

## Functional requirements

- FR-1: The catalog is exactly the set of `skills/<name>/SKILL.md` files, each self-contained and
  following the open Agent Skills standard, so `npx skills add` discovers all of them.
- FR-2: `generate.sh` derives the Claude, Codex, Cursor and Copilot wrappers from the canonical tree;
  nothing under a generated tree is written by hand.
- FR-3: The Claude Code marketplace publishes one plugin per domain plus the full bundle, and each
  plugin's published description names exactly the skills under its tree.
- FR-4: Agents (`agents/<name>.md`) are published to Claude Code only, and an agent is never counted
  as a skill.
- FR-5: Every change to the repository registers in OpenSpec, or carries a written waiver, before
  it merges.
- FR-6: The `backlog` and `execute-backlog` skills take an idea to a validated pull request through a
  GitHub Project, never merging without the person's yes.

## Non-functional requirements

- NFR-1: Every validator under `scripts/` passes on every pull request and on `master`; see
  [Operations](OPERATIONS.md#releases--versioning).
- NFR-2: A skill states what it was verified against, and a published count is checked against the
  tree rather than trusted.
- NFR-3: Anything a machine parses in a skill or script is English; prose follows the repository's
  working language.
- NFR-4: A release needs no manual step: version, changelog, tag and GitHub Release come from the
  Conventional Commits since the last tag.

## Capabilities and their specifications

| Capability | Specification |
|---|---|
| Composition of the catalog and its discovery contract | [skills-catalog](../../openspec/specs/skills-catalog/spec.md) |
| How every skill is written | [skills-authoring](../../openspec/specs/skills-authoring/spec.md) |
| Which agents exist and the checks they ship under | [agents-catalog](../../openspec/specs/agents-catalog/spec.md) |

The specifications are the source of truth and live in [openspec/specs/](../../openspec/specs/);
this table indexes them and restates nothing.

## Out of scope

- Documentation of the projects that install these skills.
- A runtime for the skills: they are instructions an assistant reads, not code it executes.

## Glossary

| Term | Meaning |
|---|---|
| Skill | An instruction file, `skills/<name>/SKILL.md`, that an assistant reads before a type of task |
| Agent | A separate worker with its own context and tool permissions; it holds no doctrine |
| Plugin | A Claude Code package that ships the skills of one domain group |
| Wrapper | A generated file that points one tool at a canonical skill |
| Rite | The spec-driven process every change to this repository goes through |
| Change | An OpenSpec proposal that registers a modification before it is made |
| Gate | A script that fails the pull request when a rule is broken |
