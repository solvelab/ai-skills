## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Read `install.sh`, scripts/smoke-install-scripts.sh, claude/global/personal-rules.md and docs/en/SETUP.md at `bdf0f25c`.
- [x] E.2 `codex --version` -> codex-cli 0.180.0. `git --version` -> git version 2.47.3.
- [x] E.3 No gaps about the manual setup.
- [x] E.4 Unrelated follow-ups: none.

## 2. Installation

- [x] 2.1 Cover discovery, rendering, backups and optional hooks in the smoke suite.
- [x] 2.2 Implement the installer and sync command.

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 `bash scripts/smoke-install-scripts.sh` -> smoke: 30/30 cases passed.
- [x] S.2 Refusals 12/12, successful paths 18/18.
- [x] S.3 No gaps in the final matrix. A separate probe covered local hooks on a linked worktree and repeated global opt-in.

## 4. Quality Gates (MANDATORY)

- [x] Q.1 Check skill frontmatter.
- [x] Q.2 Check English content.
- [x] Q.3 No skill triggers changed.
- [x] Q.4 Reused the terse body and canonical attribution patterns.
- [x] Q.5 Check identifier locale.

## 5. Validation & Closure (MANDATORY)

- [x] V.1 Validate the change strictly.
- [x] V.2 `npx -y skills add . --list` -> Found 42 skills.
- [x] V.3 Document setup and recovery.
- [ ] V.4 Archive on a separate branch after merge.
