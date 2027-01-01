---
name: code-quality
description: >-
  Reviews the code a change leaves behind and gives it a score from 0 to 100 that a script calculates: eleven checks in five
  groups (reuse, callers, size, conventions, safety), each answered with proof, and a closed list of serious problems. Use when a
  code change is ready and its quality is in question, when a diff may repeat what the project already has or break another user
  of a shared function, or when the user says "review the quality of this change", "score this diff", "is this good code",
  "is this readable", "did I duplicate something", "code quality", "dá uma nota pra esse código", "revisa a qualidade",
  "isso repete código?", "está reaproveitando o que já existe?". Agents: code-quality-reviewer (score), code-readability-reviewer (can a person read it). Do NOT use to hunt inputs that break the code
  (that is bug-hunter), to decide how much to write before writing it (that is lean-code), to compare a delivery with its
  request (the devils-advocate agent), to score a whole project, or to fix what it finds.
metadata:
  author: solvelab
  version: 1.1.0
  category: process
license: MIT
compatibility: The score script needs python3 (standard library only). The checks need read access to the work tree and git.
---

Read and follow all instructions in ~/ai-skills/skills/code-quality/SKILL.md

Reference files are in ~/ai-skills/skills/code-quality/references/ — read them when the skill instructions point to them.
