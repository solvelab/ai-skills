## 1. Evidence & Sources (MANDATORY)

- [x] E.1 Read at commit `69fa4f3` (2026-12-22): `skills/documentation/references/check-doc-structure.py`,
      `skills/documentation/references/information-architecture.md` (R1 to R7 and *Running the checks*),
      `skills/documentation/SKILL.md`, `research/strong-effort/slices.py`,
      `research/strong-effort/results/to-judge.json`, `research/strong-effort/results/verdicts.json`,
      `openspec/specs/skills-catalog/spec.md`
- [x] E.2 `openspec --version` -> `1.6.0`; `python3 skills/documentation/references/check-doc-structure.py --selftest`
      -> `16/16 injected defects detected; 7/7 boundary cases silent`; replay of the 81 recorded pages of 27 cases ->
      81 wrong answers; `gh api markdown` on two `## Setup` after `# Setup` -> `#setup`, `#setup-1`, `#setup-2`;
      on `text <!-- inline` followed by `## inside -->` -> a heading; on a one-column delimiter under two columns ->
      a paragraph; `printf 'a \xff b\n'` in a page -> `UnicodeDecodeError`
- [x] E.3 Open question: `gh api markdown` does not render alerts or front matter. Both were read from the rendered
      HTML of one public page of `github/docs`; what GitHub does with a marker after a blank first line of the quote,
      or with front matter that is not valid YAML, was not observed
- [x] E.4 Only #431 is covered. Listed as a follow-up, not performed: `check-doc-layout.py` carries the same `FENCE`
      expression and reads prose after a nested fence as code

## 2. The reading

- [ ] 2.1 Block reader: quotes, list items, fences, indented code, comments, front matter, line endings
- [ ] 2.2 Headings, tables and alerts from the reader
- [ ] 2.3 Rendered inline text, anchors with numbering, index links in every form
- [ ] 2.4 No traceback: folder named `.md`, unreadable file, broken link, bytes that are not UTF-8, narrow output encoding

## 3. The rules and their self-tests

- [ ] 3.1 R1 index choice, R2 rendered length, R3 header row and heading level, R6 level-1 end and exit code
- [ ] 3.2 Docstring: known limits and exit codes
- [ ] 3.3 One self-test per fixed case, each failing on `69fa4f3`; the exit code tested through `main`
- [ ] 3.4 `SKILL.md` version 4.4.0; the exit code and the visible text of R2 in `information-architecture.md`
- [ ] 3.5 `bash generate.sh`

## 4. Simulation & Field Proof (MANDATORY)

- [ ] S.1 The documented command run on real folders, before and after
- [ ] S.2 The 31 cases as counts, the self-test, and every page tracked in this repository with both versions
- [ ] S.3 What escaped or behaved differently than expected

## 5. Quality Gates (MANDATORY)

- [ ] Q.1 Frontmatter of `documentation` uniform
- [ ] Q.2 All touched skill content in English
- [ ] Q.3 Description triggers unchanged, or still testable
- [ ] Q.4 No duplicated doctrine
- [ ] Q.5 Every code example uses English identifiers

## 6. Validation & Closure (MANDATORY)

- [ ] V.1 `openspec validate update-doc-structure-markdown-reading --strict` green
- [ ] V.2 `npx skills add <repo> --list` finds every skill
- [ ] V.3 README and docs updated where the change alters usage
- [ ] V.4 After the merge, `openspec archive update-doc-structure-markdown-reading --yes` on its own branch and pull request
