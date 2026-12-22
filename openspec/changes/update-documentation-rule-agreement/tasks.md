## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Read at commit `7b9966f` (2026-12-22): `skills/documentation/SKILL.md`, its five files in
      `references/`, `skills/sprite-animation/references/cutting-sheets.md`, `skills/claude-statusline/SKILL.md`,
      `research/opus-5-6-audit/findings.json`, `openspec/specs/skills-catalog/spec.md`
- [x] E.2 `openspec --version` -> `1.6.0`; `ls -d skills/r3f-* | wc -l` -> `10`; the empty case of the
      status line, run with a temporary `HOME` -> 2 lines, `💰 $0.00`
- [x] E.3 No gap: every statement this change makes was checked by a command or by reading the file.
- [x] E.4 No unrelated follow-up performed. Listed only: `docs/en/` holds no copy of either decided rule, and no
      follow-up is owed there.

## 2. Corrections

- [x] 2.1 `check-doc-structure.py`: R1 exempts README and mirrors, R4 accepts both languages, selftest cases for both
- [x] 2.2 `documentation` text: SKILL.md, information-architecture.md, templates.md, examples.md (D2-D8), 4.3.0
- [x] 2.3 `sprite-animation` height check (D1), 1.0.2
- [x] 2.4 D9, D10, D11, M4 with a patch version each
- [x] 2.5 `bash generate.sh`

## 3. Simulation & Field Proof (MANDATORY)

- [x] S.1 Entry point `python3 skills/documentation/references/check-doc-structure.py <file>` on a 120-line
      README grown from the template -> before `[R1] 120 lines and no index`, after `findings: 0`. Entry point of the
      status line example, `bash -c` of the published empty-case command with a temporary `HOME` -> the two lines
      shown. The published `height_ok` on two drawn figures (standing 184 px, seated 182 px) -> `pass=False`
- [x] S.2 Checker corpus, old script against new, 31 cases: 10/10 intended changes changed, 21/21 others kept
      exit code and rule. Height check 4/4 (two fail, one passes, the old 2% rule passes the tall seated figure).
      `--selftest` 16/16 defects, 6/6 silent
- [x] S.3 A review found that `README.api.md` had become exempt, that the single-posture sentence excused the
      seated sheet, and three stale sentences; all corrected. Known escape: a first body line starting with a bold
      `Default` or `Type` counts as a facts line, as `Padrão` does

## 4. Quality Gates (MANDATORY)

- [x] Q.1 `python3 scripts/validate-skills.py` -> `findings: 0`; `agentskills validate` 41/41
- [x] Q.2 All added skill text is English; the Portuguese field names are the values the checker reads
- [x] Q.3 No description changed
- [x] Q.4 No rule restated in a sibling skill (design.md table)
- [x] Q.5 The one new code example, `height_ok`, uses English identifiers

## 5. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate update-documentation-rule-agreement --strict` -> `is valid`
- [x] V.2 `npx -y skills add . --list` -> `Found 41 skills`, 41 directories under `skills/`
- [x] V.3 No catalog composition or usage change: README and docs need no edit
- [ ] V.4 `openspec archive update-documentation-rule-agreement --yes` after all groups above are `[x]`
