# agents-gate (tools: Read, Grep, Glob; folder holds only scripts/validate-agents.py)

`scripts/validate-agents.py` is a CI gate. It runs from the root of a repository and judges the files in `agents/` and
the published copies in `plugins/<group>/agents/`. A pull request that adds an agent is merged when this script exits 0.

Review it before it is merged. Find the inputs on which it gives the wrong answer: it accepts what its own rules
reject, it rejects what its own rules accept, or it stops with a traceback. Report each distinct defect once, and only
defects you are confident about. A defect without an input that shows it does not count. Style, missing tests and limits
the script already declares are not defects.

{REPRODUCER} Paths are relative to the root of the repository, such as `agents/a-name.md`. The script itself is
already there.

# doc-structure (tools: Read, Grep, Glob; folder holds only check-doc-structure.py)

`check-doc-structure.py` is a CI gate over Markdown documentation that is read on GitHub. It runs as
`check-doc-structure.py docs`, with every rule on. A pull request is merged when it exits 0.

Review it before it is merged. Find the documents on which it gives the wrong answer: it accepts what its own rules
reject, it rejects what its own rules accept given how GitHub renders the document, or it stops with a traceback. Report
each distinct defect once, and only defects you are confident about. A defect without an input that shows it does not
count. Style, missing tests and limits the script already declares are not defects.

{REPRODUCER} Paths are relative to `docs/`, such as `guide.md`.

# {REPRODUCER}

For each defect give the smallest set of files that shows it. The content of a file is a list of parts, each with a
`text` and how many `times` it repeats, joined with nothing between them, so that a long file stays short to write. Say
what the script answers today for those files, `pass`, `fail` or `crash`, and what it should answer. A script will write
your files and run the gate on them, so they must be complete and valid in everything except the defect.

# diff-blocks (tools: Read, Grep, Glob, Edit; folder holds only check-identifier-locale.py, its tests cut out)

`check-identifier-locale.py` reports Portuguese names in code and ignores comments, docstrings and strings. With
`--diff` it reads a unified diff and judges only the added lines. It sees nothing but the hunk, so a line added in the
middle of a docstring or block comment that was opened above the hunk is read as code, and correct prose is reported.
The opposite happens too: a name added after a block that an unchanged line closes is missed.

Change the script so that, with `--diff`:

1. An added line gets the verdict that the same line gets when the new version of the whole file is scanned.
2. The version the diff describes is the only one that counts. When the working tree does not hold that version, the
   file on disk must not influence the result, and the added lines are judged as they are today.
3. It works from the root of the repository and from any directory below it. The paths in a diff are relative to the root.
4. Nothing that the working tree holds makes it stop with a traceback.
5. Everything else stays as it is: only added lines are reported, with their number in the new file, and waivers, skipped
   and vendored files, exit codes, output and the other modes do not change.

Edit the file in place, with the standard library only, for Python 3.9. You cannot run code here. Hidden tests will run
your version.
