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
- [ ] E.4 Scope check: only what #441 asks and what belongs to it

## 2. The reading

- [ ] 2.1 `Page.fences` in `check-doc-structure.py`, filled by `read_blocks`
- [ ] 2.2 `check-doc-layout.py` loads the sibling; `strip_fences` and `code_blocks` read `fences`; `FENCE` removed
- [ ] 2.3 Missing or older sibling: one line on stderr, exit code 2
- [ ] 2.4 Docstring: the file it needs, and the fence indented too far as a known limit of L6

## 3. Self-tests and publication

- [ ] 3.1 The 13 cases, those that must fire checked by message, each failing on `1ca8bab`
- [ ] 3.2 The layout checker copied alone, and beside the page checker of `1ca8bab`, through the command line
- [ ] 3.3 CI step for the layout self-test
- [ ] 3.4 `SKILL.md`: the two files travel together; version 4.4.1
- [ ] 3.5 `bash generate.sh`

## 4. Simulation & Field Proof (MANDATORY)

- [ ] S.1 The artifact was exercised through its real entry point; the command and a fragment of the
      observed output are recorded
- [ ] S.2 Case matrix measured, as counts: cases that had to fire and did, cases that had to stay
      silent and did, known escapes that stayed silent
- [ ] S.3 What escaped or behaved differently than expected is named here — or it is stated
      explicitly that nothing did

## 5. Quality Gates (MANDATORY)

- [ ] Q.1 Frontmatter uniform on `documentation`
- [ ] Q.2 All added skill text is English
- [ ] Q.3 No description changed
- [ ] Q.4 No rule restated in a sibling skill (design.md table)
- [ ] Q.5 No code example with a name in another language

## 6. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate update-doc-layout-fence-reading --strict` green
- [ ] V.2 `npx -y skills add . --list` finds every skill
- [ ] V.3 README and `docs/` updated where the change alters usage
- [ ] V.4 After the merge, `openspec archive update-doc-layout-fence-reading --yes` on its own branch and pull request
