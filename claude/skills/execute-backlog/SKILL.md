---
name: execute-backlog
description: >-
  Execute an existing GitHub backlog item end-to-end: locate the issue (number, URL or search),
  validate it is complete, re-analyze the repo/workspace, present an implementation plan
  for approval BEFORE touching code, implement on a branch with tests, run the repo's validations,
  tick the criteria evidence proves, open pull request(s) with Closes #n, move the
  Project item to review, and on the person's yes merge and check the card reached Done; on a parent
  issue, run its next free part. Use when the user invokes /execute-backlog <n>, says "implement
  issue #N", "execute this backlog item", "pick up this ticket", or wants an existing issue turned
  into a PR. Second half of the backlog-first rite: consumes the backlog skill's item.
  With a spec-driven workflow (an openspec/ directory) it re-checks the item's spec verdict and
  validates the change strict before the plan. Do NOT use for creating backlog items (that is
  backlog), for merging PRs this run did not open, for deploying, or for non-GitHub trackers.
metadata:
  author: solvelab
  version: 1.23.1
  category: process
license: MIT
compatibility: >-
  Requires the gh CLI (>= 2.73) authenticated with project,read:project scopes, write access to
  the affected repositories, and a local clone (repo mode) or workspace with clones (workspace
  mode). python3 (stdlib only) for the card script. Reuses the backlog skill's config files.
---

Read and follow all instructions in ~/ai-skills/skills/execute-backlog/SKILL.md

Reference files are in ~/ai-skills/skills/execute-backlog/references/ — read them when the skill instructions point to them.
