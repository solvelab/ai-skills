---
name: backlog
description: >-
  Turn a natural-language idea into a structured GitHub backlog item: analyze the repository (or
  multi-repo workspace), draft a rich issue (summary, problem, scope, criteria, risks, files),
  preview it for approval, then create it and add it to the configured GitHub Project v2
  with the card set (type, parent, blockers, Status/Priority/Size/Estimate) via the gh CLI; or refine
  the one issue you name. Use when the user invokes /backlog <idea>, says
  "create a backlog item", "add this to the backlog", "turn this idea into an issue", "groom this
  idea", "refine issue #N", or wants an idea registered in a GitHub Project. Entry point of the backlog-first rite:
  execute-backlog turns the item created here into a branch and a pull request. In a repository with
  a spec-driven workflow (an openspec/ directory) the item declares its spec verdict: a change
  id or a written waiver. Do NOT use for implementing an existing issue (that is execute-backlog),
  for creating pull requests, or for non-GitHub trackers (Jira, Linear, Trello).
metadata:
  author: solvelab
  version: 1.17.0
  category: process
license: MIT
compatibility: >-
  Requires the gh CLI (>= 2.42; issue type, parent and blocker links need >= 2.94.0, without them it
  warns and goes on) authenticated with project,read:project scopes and write access to the target
  repository. Works in any git repository or multi-repo workspace directory.
---

Read and follow all instructions in ~/ai-skills/skills/backlog/SKILL.md

Reference files are in ~/ai-skills/skills/backlog/references/ — read them when the skill instructions point to them.
