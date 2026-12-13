---
name: english-coach
description: >-
  Short English practice at the end of the assistant's final reply, for someone who works in
  Portuguese and is learning English from zero: one chunk tied to its meaning, one optional
  question, graded and recorded by a hook script, never by the model. Use when the user says "me
  ensina inglês enquanto trabalho", "quero praticar inglês aqui", "english coach", "practice
  English while I work", "teach me English as we go", or, once it is installed, a control phrase:
  "pausar inglês", "retomar inglês", "inglês mais fácil", "inglês mais difícil", "como estou indo
  no inglês". Also when a reply ends with a block titled "Inglês de hoje" that the assistant has
  to copy. Do NOT use for translating a text, for the language of code, commits or docs (that is
  `code-locale`), or for reviewing or correcting someone's English writing.
metadata:
  author: solvelab
  version: 1.0.0
  category: learning
license: MIT
compatibility: >-
  The block needs Claude Code with the `ai-skills-learning` plugin and python3, because a plugin
  hook produces it. In any other tool, or in the full `ai-skills` bundle, the skill only explains
  what the block is.
---

Read and follow all instructions in ~/ai-skills/skills/english-coach/SKILL.md

Reference files are in ~/ai-skills/skills/english-coach/references/ — read them when the skill instructions point to them.
