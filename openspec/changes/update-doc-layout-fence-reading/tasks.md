## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Read at commit `1ca8bab` (2026-12-22): `skills/documentation/references/check-doc-layout.py`,
      `skills/documentation/references/check-doc-structure.py`, `skills/documentation/SKILL.md`,
      `skills/documentation/references/information-architecture.md` (*Running the checks*),
      `skills/code-locale/references/check-prose-locale.py` (`load_sibling`), `.github/workflows/ci.yml`,
      `openspec/specs/skills-catalog/spec.md`
- [x] E.2 `openspec --version` -> `1.6.0`; `python3 skills/documentation/references/check-doc-layout.py --rules L6` on the
      example of #441 -> `[L6] 1 code block(s) differ from the source`; on a pair whose only difference is inside the
      nested block -> `findings: 0`; `python3 skills/documentation/references/check-doc-layout.py .` -> `findings: 7`;
      `gh api markdown` on a fence opened on a list item's line, and on a mark indented by four inside a fence -> one
      code block each, and `<h2>` for the heading after it
- [x] E.3 Open question: whether projects outside `solvelab` and `didevlab` copied only `check-doc-layout.py` was not
      established; the code search covered those two owners and returned 0
- [x] E.4 Only #441 and what belongs to it. Follow-ups: none

## 2. The reading

- [x] 2.1 `Page.fences` in `check-doc-structure.py`, filled by `read_blocks`
- [x] 2.2 `check-doc-layout.py` loads the sibling; `strip_fences` and `code_blocks` read `fences`; `FENCE` removed
- [x] 2.3 Missing or older sibling: one line on stderr, exit code 2
- [x] 2.4 Docstring: the file it needs, and the known limits: a fence indented too far, in front matter or in a comment

## 3. Self-tests and publication

- [x] 3.1 The 13 cases, the byte order mark and U+2028, those that must fire checked by message, each failing on `1ca8bab`
- [x] 3.2 The layout checker copied alone, and beside an older, a broken and an exiting page checker, through the
      command line
- [x] 3.3 CI step for the layout self-test
- [x] 3.4 `SKILL.md`: the two files travel together; version 4.4.1. `information-architecture.md`: the exit code 2
- [x] 3.5 `bash generate.sh`

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 Entry point `python3 skills/documentation/references/check-doc-layout.py --rules L6 <repository>` on the example of
      #441 -> `[L6] 1 '##' sections against 2 in the source`, as without the block; on a different nested block ->
      `[L6] 1 code block(s) differ from the source` (before: `findings: 0`). The copy in `plugins/` answers the same.
      Beside the page checker of `1ca8bab` -> `needs check-doc-structure.py in the same folder`, exit 2; alone, the same
- [x] S.2 `--selftest` of the layout checker: 39/39 defects, 8/8 silent, 4/4 siblings; 15 of the 19 new cases fail on
      `1ca8bab` and 4 guard what was right there. The page checker's: 33/33, 40/40, 4/4. Both also on Python 3.9 and
      3.12. 16/16 one-line mutations caught. This repository: the same 7 layout findings, and the same output of the
      page checker on every tracked page
- [x] S.3 Escaped, and written as known limits: a fenced block inside an HTML comment (a regression, 6 of 25,893 files,
      none read differently), a fence indented too far, a page that opens with a rule read as front matter

## 5. Quality Gates (MANDATORY)

- [x] Q.1 Frontmatter uniform on `documentation`
- [x] Q.2 All added skill text is English
- [x] Q.3 No description changed
- [x] Q.4 No rule restated in a sibling skill (design.md table)
- [x] Q.5 No code example with a name in another language

## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate update-doc-layout-fence-reading --strict` green
- [x] V.2 `npx -y skills add . --list` -> `Found 41 skills`, 41 directories under `skills/`
- [x] V.3 `SKILL.md` says the two files travel together, and `information-architecture.md` when the exit code is 2. README and `docs/` describe none of what changed
- [ ] V.4 After the merge, `openspec archive update-doc-layout-fence-reading --yes` on its own branch and pull request
