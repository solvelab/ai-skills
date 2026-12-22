---
name: code-locale
description: >-
  Decides which natural language each artifact is written in: prose follows the repository's
  working language, anything a machine parses is English. Use when naming a variable, function,
  class, file, route, query param, DB table or column, enum value, event, config key or log field;
  when reviewing a diff that introduces names; when a backlog item in another language becomes
  code; when a domain term like CPF, CNPJ, boleto, PIX or nota fiscal may keep its name; when an
  external API's payload is in another language; or when the user says "código em português",
  "nome de variável em inglês", "rota em português", "traduz esse nome", "identificador em
  inglês", "should this be in English", "our code is half Portuguese", "naming convention",
  "ubiquitous language", "anti-corruption layer". Do NOT use for commit subjects or PR bodies
  (that is conventional-commit), for docs prose (that is documentation), for case style or test
  naming (each stack's skill), or for i18n and user-facing translation.
metadata:
  author: solvelab
  version: 1.8.5
  category: process
license: MIT
compatibility: >-
  The doctrine is stack-agnostic and needs no runtime. The shipped detectors
  `references/check-identifier-locale.py` and `references/check-prose-locale.py` need Python 3.9+
  and no third-party package; they tokenize Python, Lua, JavaScript, TypeScript, C#, Rust, SQL,
  YAML, JSON and Bash (the prose one also Markdown) and report any other file type as skipped. The
  optional hook `locale-rite.py` (linked from the body) was built against Claude Code 2.1.246 and
  exits silently anywhere else.
---

# Code locale — prose follows the repo, the machine layer is English

> **Verified against**: `Python 3.14.5` · `Claude Code 2.1.261`. Probed on 2026-12-12:
> `references/check-identifier-locale.py --selftest` (9 content tiers fire, 19 clean cases silent,
> 6 path tiers fire, 11 path cases silent, 2 en-unknown tiers fire, 5 silent, 7 block cases),
> `references/check-prose-locale.py --selftest` (49 cases, the declaration through the real entry
> point included; run again on 2026-12-13), `locale-rite.py --selftest` (13 PostToolUse, 12 PreToolUse
> and 22 prose decisions) and `locale-stop-gate.py --selftest` (64 decisions in throwaway git repositories) all
> pass; the Rust profile also ran on 52 `.rs` files of a real project, with no false gating finding.
> Both hooks are the ones wired in `~/.claude/settings.json` of the session that wrote
> this. Both detectors use only the standard library; the earlier probe on `Python 3.11.2` is the
> one the identifier tiers were first measured on.

**Prose follows the repository's working language. Anything a machine parses is English.**
This skill covers the prose/machine boundary, the untranslatable-domain-term exception and its
gate, the grooming glossary, the new-code-only migration policy, and a shipped detector a
repository can wire into CI.

The boundary is drawn by *what consumes the artifact*, not by who wrote it. A commit body and a
code comment have the same audience, so they land on the same side. A route segment and a database
column have no audience at all, so they land on the other. That is the only cut a reviewer can apply
without a taste debate.

- **Per-stack enumeration, wrong → right pairs**: `references/boundary-map.md`
- **Producing and consuming the PT→EN glossary**: `references/glossary-protocol.md`
- **Existing names: the three migration tiers**: `references/migration.md`
- **The detector** — measures the path of every file it is given and the contents of the types
  it tokenizes: `references/check-identifier-locale.py`
- **The prose detector** — measures comments, docstrings and Markdown paragraphs against the
  language a repository declares in `.code-locale`: `references/check-prose-locale.py` (the two
  function-word lists it counts, and how they were built: `references/prose-words.SOURCE.md`)
- **Adopting the gate in a repository, without the assistant**: the pre-commit hook
  `references/pre-commit-locale.sh` and the CI step `references/ci-step.md` (section *Wire it in
  one minute*)

## The two layers

| Layer | Language | What belongs to it |
|---|---|---|
| **Prose** | the repository's working language | commit subjects and bodies, PR titles and bodies, issue text, ADRs, README and docs, **code comments and docstrings**, user-facing strings and i18n catalogs, error messages shown to end users, the human sentence part of a log line, seeded content and data |
| **Machine** | English, ASCII | variables, constants, parameters, fields; functions, methods, classes, types, interfaces, enums; module, package, **file and directory names**; REST path segments and query params; custom HTTP header names and JSON body field names; DB schemas, tables, columns, indexes, migration slugs; enum values, status tokens and error codes; event, topic, queue and channel names; config keys (env vars, YAML keys, KV paths, CLI flags); structured-log field keys and metric names; test function names |

Two rules that resolve most arguments before they start:

1. **ASCII, always.** Even when a domain noun is kept, it is deaccented. Accents break shell
   quoting, URL encoding, DB collations, case-folding and some CI toolchains.
2. **Portuguese lives in the values, never in the keys.** `{"status": "pending", "label": "Pendente"}`
   is correct on both halves.

**One exception, for issue text only.** The user's rules may fix one language for the issue tracker in
every repository. That language then wins over the repository's working language, and everything else
in the prose row stays as it was. How an item's language is chosen, shown and checked is `backlog`.

## The domain-term exception, and the gate that keeps it small

A term with legal or regulatory meaning and no faithful English translation is **kept**, deaccented,
inside English grammar: `validateCpf()`, `notaFiscalStatus`, `POST /invoices/{id}/nota-fiscal`,
column `nota_fiscal_number` — not `nota_fiscal_numero`.

A CPF is not a "tax id". A Nota Fiscal is a SEFAZ document with statutory semantics. `boleto` names
an instrument no English word denotes. Inventing `taxpayerRegistryNumber` destroys traceability to
the law, to the regulator's schema and to the payment provider's API, and guarantees two developers
invent two different translations. This is DDD's ubiquitous language: the shared vocabulary covers
domain **terms**, and says nothing about plumbing verbs — `criarPedido`, `buscarUsuarios` and
`salvarDados` translate the plumbing, which carries no domain meaning at all.

**The exception is narrow on purpose.** It covers named instruments — a document, a registry, a tax
regime, a payment rail — not any word that feels domain-flavoured. `simples` is the ordinary
adjective and stays English; only `simples_nacional` names the regime. `pedido`, `entrega` and
`saldo` all have exact English names and are not exceptions. If you cannot point at the law, the
regulator or the provider's API that fixes the term, it is not one.

**The gate is what makes the exception usable.** A kept term is legitimate only when:

- the backlog item's Glossary lists it in the *keep-as-is* column, or
- the code carries an inline waiver naming the reason:

```python
# locale-ok: SEFAZ fiscal document, no faithful English translation
nota_fiscal_number: str
```

During a run of `execute-backlog` the second line is not enough by itself: a term the Glossary does not list
always stops the run and asks, and the waiver is written after the answer. Outside that run the inline reason is enough.

An unlisted foreign noun is a defect, not a domain term. Without this gate, "it is a domain term" is
an unlimited escape hatch and the rule means nothing. Requiring a reason also puts every exception
in front of a reviewer.

## A foreign API that speaks another language stops at the adapter

Mirror the wire names **exactly** inside the adapter or transport schema — fidelity to the wire
beats purity, because renaming a wire field is a bug factory — and translate to the English domain
model at exactly one mapping point. The mirrored names live under `adapters/<vendor>/` or
`schemas/external/` and never appear past the mapper. This is Evans' anti-corruption layer.

```python
class InvoiceWire(BaseModel):
    number: str = Field(alias="numeroDocumento")
    issued_at: datetime = Field(alias="dataEmissao")
```

`react-api-client` ships the JavaScript instance of the same boundary: its zod parser transforms the
wire shape into the domain model, and that transform is the anti-corruption layer.

## Never improvise a translation

A name invented on the spot is an unverified claim about the domain. Take it from the codebase, take
it from the item's Glossary, or ask — the general form of this rule, and the research ladder behind
it, is `verify-before-claiming`. Two developers improvising independently produce two names for one
concept, which is worse than either language used consistently.

The decision is cheapest at grooming time, which is why the backlog item carries the glossary and
`execute-backlog` surfaces it in the plan before any file is touched
(`references/glossary-protocol.md`).

## Reviewing a diff

```bash
# added lines only — this is the enforcement mode, and it is what makes the rule adoptable
git diff origin/main... | python3 references/check-identifier-locale.py --diff -

# a specific file, or a whole tree once a repository is already clean
python3 references/check-identifier-locale.py src/orders/service.py
```

Read the output as a prompt, not a verdict: every finding prints `path:line:token` plus the exact
waiver line to add. A finding the author judges correct as written costs one `locale-ok:` comment
with a reason. **The waiver covers its own line and the next one** — put it on the offending line or
immediately above it, never at the top of a block, where it will not reach. **The check declares what escapes it in its own docstring** — a curated word list is
not a language model, so a passing run is not proof of compliance, and names outside its reach are
reviewed by hand.

**The path is checked too**, because a file and a directory are named by the machine layer like any
identifier. The path measured is the one relative to the working directory — a Portuguese folder
*above* the project is not the project's machine layer. In `--diff` mode only files the diff **adds**
have their path measured: renaming an existing file is the migration policy's decision, not the
check's. A file name has nowhere to carry `# locale-ok:`, so its only waiver is the allowlist file
`.identifier-locale-allow` — one path or segment per line — and the finding prints the line to add.

Probed on 2026-08-14 with `Python 3.14.5`; the detector uses only the standard library, so it has no
pinned dependency.

## Two questions, not one

The tiers above ask **"is this word Portuguese?"**. That question has a floor no list can raise: the
open vocabulary is the whole language, so a noun outside the lexicon is treated as approved. Adding
words fixes one word at a time — measured, and the reason `prazo` and `chave` walked through a check
that had just been extended twice.

The check therefore asks a second question — **"is this word English?"** — and reports every segment
it does not recognise, from a word list shipped beside it (public domain; provenance, licence and the
measurement that rejected the host's dictionary are in `references/english-words.SOURCE.md`).
Vocabulary that belongs to programming rather than to English lives in `references/programming-words.txt`;
entries that the imported list carries but are not English at all are subtracted in
`references/not-english.txt`, one audited line each. A segment that splits into two known words is
known, so ordinary compounds never become manual entries.

That question is **advisory**: it prints, it counts separately, and it does not fail the run. Gating
a closed-world question on day one turns a legacy tree red and gets the check switched off in a week
— the same reason `--diff` is the adoption mode. `--gate-unknown` is there for a repository that has
measured its own noise and wants the gate.

```bash
# what it looks like on a repository that is already English — measured here, 977 segments
python3 references/check-identifier-locale.py .     # advisory: 4 segments (0.41%)
```

Precedence is fixed: a segment a Portuguese tier already reported is never reported again by the
English one. High confidence is what the reader sees first.

## Prose follows the repository

The first half of the rule — comments, docstrings and docs in the repository's working language —
was doctrine without a measurement until #179: the identifier detector strips the prose before it
looks, and nothing reported a Portuguese service whose comments were all English (measured on one:
78 of 106 comments with four words or more). The prose detector closes that, **only where the
repository says what its language is**.

**The declaration.** A file `.code-locale` at the repository root, one `key: value` per line, `#`
opens a comment:

```
prose: pt-BR
```

`pt-BR`, `pt`, `en` and `en-US` are accepted and normalised to `pt`/`en`; any other value is an
error (exit 2) that names the file and the accepted values — a typo must not open or close the gate
in silence. Without the file the prose direction is **silent everywhere** — detector, session
hooks, pre-commit hook, CI step — and `--explain` says so:

> [!NOTE]
> **A documented exception, and a known gap.** A repository that documents in two languages keeps an
> English source tree and a mirror in its own language (`documentation`). The declaration above is
> one language for the whole repository and has no per-path scope, so in such a repository the tree
> in the language it does not declare reads as foreign to the prose detector. Until the declaration
> learns a path scope, the exit is the detector's own: `--exclude` that tree, or leave the repository
> undeclared. Never silence the gate for the whole repository to accommodate the mirror.

```bash
python3 references/check-prose-locale.py --explain .          # what is declared, or why it is silent
git diff origin/main... | python3 references/check-prose-locale.py --diff -   # added lines, the adoption mode
python3 references/check-prose-locale.py --prose pt-BR --report src/          # a foreign tree, no file written
```

**What is measured.** A run of consecutive comment lines, a whole docstring, a whole block comment
is one fragment, anchored at its first line; a Markdown paragraph outside fences and frontmatter is
one fragment. Each is cleaned — quoted spans, inline code, URLs, paths, identifiers, numbers,
`#tags`, kebab-case tokens — and its words are counted against two closed lists of function words, one per language,
that share no entry (`references/prose-words-pt.txt`, `references/prose-words-en.txt`;
`references/prose-words.SOURCE.md` records the ambiguity rule that keeps `a`, `no`, `do`, `for`,
`so` out of both). A fragment under four words, one that is mostly code, or one with no function
word at all is **skipped and counted**, never passed; so are a linter pragma (`# pylint: disable=…`,
`# noqa`, `# type: ignore`, `eslint-disable`) and a copyright or license header inside a source
file (`Copyright (c)`, `SPDX-License-Identifier`, `Licensed under the`), which stay verbatim in the
license's own language. A comment or docstring reads as the wrong
language only when that language's hits dominate; it is **gating** only with three uncontested hits
(`hits_wrong >= 3` and `hits_right == 0`), advisory below that; a Markdown paragraph is always
advisory. Precision first: calibrated before publishing on the service above (42 gating findings,
42 true after reading each one), on this catalog under a temporary `prose: en` (0 gating findings
over its skill and hook trees), and on the archived changes under `prose: pt-BR` (0 gating findings).

**What escapes it** — declared in the detector's own header, the same way as the identifier tiers:
string literals, user-facing strings and log messages are never judged (a log key is machine layer,
a log message is prose whose reader may speak another language — decided, not forgotten); only
Portuguese and English; function words rather than a dictionary, so a comment made of nouns alone
is invisible; text inside code fences of a `.md`; and recall is partial by design, because a gate
that denies a correct write is switched off within a week.

**The exits** are the ones this skill already has: `locale-ok: <reason>` on the fragment's line or
the line above (the same marker, a new reason), the path or a segment of it in
`.identifier-locale-allow` (the same file — `LICENSE*`, `CHANGELOG*`, `NOTICE*` and vendored trees
are skipped without being asked), and `LOCALE_RITE_MODE=inform` for the session hooks. Or translate
it.

**Where it runs.** The session hook denies a comment or docstring in the wrong language on
`PreToolUse` and reports a Markdown paragraph as advisory on `PostToolUse`; the Stop gate measures
the uncommitted diff; the pre-commit hook and the CI step (`references/pre-commit-locale.sh`,
`references/ci-step.md`) run the prose detector beside the identifier one when `.code-locale`
exists at the repository root. All four are silent without the declaration; with it, the pre-commit
hook refuses a commit when the prose detector is not beside the identifier one (download mode
fetches that one alone) — a gate that cannot measure must not approve.

**This catalog does not declare.** Its README and skills are English and its change records are
Portuguese — a mixed repository, on purpose; declaring either language would put half of it in the
wrong one. The gap is stated here rather than papered over with a per-directory rule that no other
repository needs.

## Catching it at the write, not at the review

A review-time check catches the name after it is written, spread across a diff, when renaming costs
the most. The hook [`locale-rite.py`, in the catalog repository under
`claude/global/hooks/`](https://github.com/solvelab/ai-skills/blob/master/claude/global/hooks/locale-rite.py),
closes that distance: it runs on the two harness events around a file write and feeds the path and the
content to the same check.

- **Before the write (`PreToolUse`) it denies** one that carries a gating finding: a Portuguese identifier
  in the added content, a Portuguese segment in a path the write creates, or, where `.code-locale` declares the
  prose, a comment or docstring clearly in the other language. The file is not written, and the reason lists the
  findings and the exits. A denied write is the rule working, not a fault of the tool: rename, or take one of the
  exits. During a run of `execute-backlog`, a domain term outside the Glossary asks first.
- **After the write (`PostToolUse`) it informs**: words the check is not sure about, and the name of a file
  that already existed. The write stands.

Silent when the write is clean. `LOCALE_RITE_MODE=inform` turns the denial off for the session.

This exists because doctrine in context was measured to be insufficient: with this skill installed
and the rule loaded, Portuguese identifiers and file names still reached code in new sessions. The
same argument the repository already applies to its other rites applies here — enforcement must not
depend on the assistant noticing a rule it already has.

The findings travel in the field the harness reads for each event, not on plain standard output;
the hook's own docstring records the probe that established which one. Wiring: the README's hooks
section.

## Wire it in one minute

The session hook above exists only where a harness runs it with this machine's settings. A
repository adopts the same detector on its own, for every tool and every human, with one file or one
YAML block — both invoke `check-identifier-locale.py --diff` on added lines only, pin it to a tagged
release of the catalog, and print the exits the *Reviewing a diff* section already explains:

- **Pre-commit hook**: [`references/pre-commit-locale.sh`](references/pre-commit-locale.sh) — copy
  to `.git/hooks/pre-commit` (or into a `core.hooksPath` directory); it finds the detector in a local
  clone or downloads it once, digest-checked, and refuses a commit whose staged diff adds a
  non-English name.
- **CI step**: [`references/ci-step.md`](references/ci-step.md) — a copy-paste GitHub Actions job
  (`pull_request`, `fetch-depth: 0`, `curl` at a tag with `sha256sum -c`,
  `git diff origin/<base>...HEAD | python3 check-identifier-locale.py --diff -`).

Each layer catches a different moment, and each has a hole the next one covers:

| Layer | Runs | Catches | Misses |
|---|---|---|---|
| Session hook (`locale-rite.py`, the catalog's global rules) | on the assistant's `Write`/`Edit`, in a Claude Code session with the hook wired | the name at the moment it is written, before it spreads across a diff; the comment too, where `.code-locale` declares the prose | every other tool (Codex, Cursor, Copilot), a human typing in an editor, a machine without the wiring; a file written through Bash; a word it is not sure about, which it reports after the write and does not deny |
| Pre-commit hook | on `git commit`, on the author's machine | the staged diff of any author and any tool, before it leaves the machine — prose too, where `.code-locale` exists | `git commit --no-verify`, rebases and merges, a clone that never installed it; only added lines in tokenized file types; prose in download mode |
| CI step | on every pull request | the pull request's added lines regardless of how they were produced or bypassed — prose too, with the extra step and the declaration | direct pushes to the default branch (branch protection's job); existing content; the advisory tier unless the word lists are shipped |

Each file states in its own header what it does not cover; a green run at any layer is a
measurement of what the tiers reach, not proof of compliance.

## Existing code

New code is English. Existing names are not renamed for their own sake, and a contract-bearing name
— a route, a persisted column, an event name, a deployed config key — is never renamed in place.
The three tiers and the expand/contract recipe are in `references/migration.md`.

## See also

- `verify-before-claiming` — the general rule that an improvised name is an unverified claim.
- `conventional-commit` — commit subjects follow the repo's language; this skill governs the code
  the commit carries.
- `documentation` — docs prose follows the project's language; identifiers quoted in docs are copied
  from the code.
- `backlog` / `execute-backlog` — where the glossary is produced and consumed.
- `bug-hunter` — a rename that crosses a wire boundary is a compatibility change and needs a test.
- `react-api-client` — the shipped JavaScript instance of the anti-corruption boundary.
- `lean-code` — the other inline marker (`lean: <ceiling> -> <trigger>`); the coexistence rule — `locale-ok:`
  on the line above the name, `lean:` trailing the code line, one marker per comment — lives there.
