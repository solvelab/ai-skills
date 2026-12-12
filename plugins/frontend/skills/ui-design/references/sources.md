# Sources

The rules in this skill were written from the case in `SKILL.md`, from measurements made for it, and
after reading the works below. The wording is this catalog's own: no sentence was copied, so the
skill is published under MIT. Each source is fixed at the commit that was read.

| Source | Read at | Files | Licence |
|---|---|---|---|
| [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable/tree/4f956490f0056ae1ff5ea80372cf56e83c001d3c) | `4f95649` | `operate.md`, `mode-operate.md`, `craft-floor.md`, `clarify.md`, `onboard.md` | Apache-2.0 |
| [`vercel-labs/web-interface-guidelines`](https://github.com/vercel-labs/web-interface-guidelines/tree/434b7f91364665f2f733b310ec54809bf8f37937) | `434b7f9` | `command.md` | MIT |
| [`anthropics/skills`](https://github.com/anthropics/skills/tree/ca45fc496a3436251f191354091d557da31c15b5) | `ca45fc4` | `frontend-design/SKILL.md` | Apache-2.0 |
| [WCAG 2.2](https://www.w3.org/TR/WCAG22/) | 2026-12-12 | criteria 1.4.1, 1.4.3, 1.4.10, 1.4.11, 2.1.1, 2.4.7, 2.5.8, 3.3.2, 4.1.2, 4.1.3 | W3C; cited by number |

What each one informed:

- **impeccable**: the separation between a screen for work and a page that persuades, the calm
  defaults for the first, the states every component needs, how to write labels, errors and empty
  screens, and much of the list of refused looks.
- **web-interface-guidelines**: the keyboard, form and motion rows of the floor. This skill departs
  from it in two points: titles and buttons use sentence case, not title case, and a submit button
  may be disabled when the reason is beside it.
- **frontend-design**: the idea of one memorable element with everything else quiet, naming things by
  what the user recognises, one name per action from the button to the message, and the refused looks
  that the list marks with its name. Its bold aesthetic direction is for pages that persuade, and
  was left out.

Nothing here is fetched at run time. To update, read a newer commit, change the rules that deserve
it, and change the commit in this table.
