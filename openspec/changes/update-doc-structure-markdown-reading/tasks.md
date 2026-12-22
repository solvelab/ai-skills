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

- [x] 2.1 Block reader: quotes, list items, fences, indented code, comments, front matter, line endings
- [x] 2.2 Headings, tables and alerts from the reader
- [x] 2.3 Rendered inline text, anchors with numbering, index links in every form
- [x] 2.4 No traceback: folder named `.md`, unreadable file, broken link, bytes that are not UTF-8, narrow output encoding

## 3. The rules and their self-tests

- [x] 3.1 R1 index choice, R2 rendered length, R3 header row and heading level, R6 level-1 end and exit code
- [x] 3.2 Docstring: known limits and exit codes
- [x] 3.3 One self-test per fixed case, each failing on `69fa4f3`; the exit code tested through `main`
- [x] 3.4 `SKILL.md` version 4.4.0; the exit code and the visible text of R2 in `information-architecture.md`
- [x] 3.5 `bash generate.sh`

## 4. Simulation & Field Proof (MANDATORY)

- [x] S.1 Entry point `python3 skills/documentation/references/check-doc-structure.py --exclude 'spikes/*' README.md docs/`
      -> before `findings: 0 in 6 file(s)`; after `docs/en/SKILLS.md:5: [R1] the index misses 3 of 11 sections`, exit 1:
      three links land on an earlier `###` of the same name. On a folder `guide.md/` holding a page with one long
      section -> before `IsADirectoryError`, after the `[R6]` line and exit 0
- [x] S.2 The recorded pages of 27 cases: 77/81 right after, 0/81 before; the other 4 are the R4 known limit. The four
      cases with hand-written pages: 4/4. `--selftest`: 33/33 defects, 40/40 silent, 4/4 command lines; each of the 30
      fixed cases fails on `69fa4f3`. Every tracked page, 1121 files: 1082 findings before, 1021 after, each difference
      explained in the pull request. 20,000 random pages against cmark-gfm: 19,861 equal
- [x] S.3 The adversarial review found ten points: nine fixed, one (an `<a name>` written by hand) written as a
      known limit. It also found three self-tests that passed for the wrong reason; each gained a case that does not.
      Escapes that stay are in the docstring

## 5. Quality Gates (MANDATORY)

- [x] Q.1 `python3 scripts/validate-skills.py` -> `skills checked: 41   findings: 0`
- [x] Q.2 All added skill text is English; Portuguese and Hindi appear only as test page content
- [x] Q.3 No description changed
- [x] Q.4 No rule restated in a sibling skill (design.md table)
- [x] Q.5 No code example added to the skill text

## 6. Validation & Closure (MANDATORY)

- [x] V.1 `openspec validate update-doc-structure-markdown-reading --strict` -> `is valid`
- [x] V.2 `npx -y skills add . --list` -> `Found 41 skills`, 41 directories under `skills/`
- [x] V.3 `information-architecture.md` updated: exit codes, visible text, index choice, repeated headings. README and
      `docs/` describe none of it
- [ ] V.4 After the merge, `openspec archive update-doc-structure-markdown-reading --yes` on its own branch and pull request
