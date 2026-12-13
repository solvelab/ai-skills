---
name: english-coach
description: >-
  Short English practice in a card above the prompt, outside the conversation, for someone who works
  in Portuguese and is learning English from zero: one chunk tied to its meaning and one optional
  question, answered by a press or by typing, graded and recorded by a script and never by the
  model. Use when the user says "me ensina inglês enquanto trabalho", "quero praticar inglês aqui",
  "english coach", "practice English while I work", "teach me English as we go", or asks how the
  English card works, how to pause it, change its level or remove it: "pausar inglês", "inglês mais
  fácil", "onde fica meu progresso no inglês". Do NOT use for translating a text, for the language of
  code, commits or docs (that is `code-locale`), or for reviewing or correcting someone's English
  writing.
metadata:
  author: solvelab
  version: 1.0.0
  category: learning
license: MIT
compatibility: >-
  The card needs Claude Code 2.1.345 with the `ai-skills-learning` plugin and python3, because a
  plugin draws it. In any other tool, or in the full `ai-skills` bundle, the skill only explains
  what the card is.
---

Read and follow all instructions in ~/ai-skills/skills/english-coach/SKILL.md

Reference files are in ~/ai-skills/skills/english-coach/references/ — read them when the skill instructions point to them.
