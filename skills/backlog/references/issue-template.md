# Issue template

Title: short, imperative, outcome-focused (max ~70 chars). Prefix nothing — the issue type, labels
and fields carry type and priority.

Omit any section that does not apply — an empty heading is worse than no heading. Every claim about
the codebase must come from the context-collection step (real paths, real modules). Write the issue,
headings included, in the language step 8 decided (`../SKILL.md`, *Language of the item*), with the
names of *Section names* below. That governs the issue's **prose only** — the code the item produces
is English regardless (`code-locale`), so fill the Glossary section below and leave no name to be
improvised at implementation time.

The order is the reader's: first what the person approving decides on, then what they do not need to
decide, then the technical material in a collapsed block. Keep the blank line after `</summary>` —
without it GitHub shows the Markdown inside as plain text. A checkbox never goes inside a collapsed
block: whoever approves reads the acceptance criteria, and whoever executes ticks them.

```markdown
## Summary

Up to three lines: what changes and for whom. No file path, no acronym. Someone who reads only this
understands the idea.

## Problem

The gap or pain. Why the current state is insufficient.

## Goal

The outcome once done — observable, one paragraph.

## Scope

- Bullet list of what IS included.

## Out of scope

- Explicitly excluded work (prevents scope creep in execution).

## Acceptance criteria

- [ ] Verifiable statements, testable one by one.
- [ ] When the item produces code: new identifiers, routes, keys and event names follow the Glossary
      and `code-locale`.

## Context

What exists today, in this repo, that this idea touches. Cite real files/modules
(`path/to/module.py`) and current behavior. A related issue that blocks nothing is mentioned here.

## Functional requirements

- FR1 …
- FR2 …

## Dependencies

- Only what is not an issue: a service, a credential, a decision. An issue that blocks this one is a
  native link on the card, and is not repeated here.

## Risks

- Risk → mitigation, one line each.

## Test strategy

How this will be validated (unit/integration/manual), following the repo's existing test
conventions (cite the test dir/framework found).

## Affected repositories   <!-- workspace mode only -->

- `org/repo-a` — role in the implementation (primary).
- `org/repo-b` — role.

<details>
<summary><b>Technical details</b></summary>

### Glossary   <!-- required when the item produces code -->

| Term | Identifier (EN) | Origin |
|---|---|---|
| pedido | `order` | already used in `app/models/order.py` |
| entrega | `delivery` | new — decided here |
| nota fiscal | `nota_fiscal` | keep-as-is: legal document, no faithful translation |

Harvest before deciding: every row is either taken from what the codebase already calls the concept,
or marked `new — decided here`. A term neither the codebase nor the user resolves is a gap question,
never a translation invented in the draft. Protocol: `code-locale`.

### Technical requirements

- TR1 … (constraints: stack, patterns to follow — cite existing conventions/files)

### Spec rite   <!-- required when a target repo runs a spec-driven workflow -->

- Workflow / schema: `openspec`, schema `<name>` (from `openspec/config.yaml`; absent → vanilla)
- Policy: `required` (from `spec_rite.policy`, or the fail-closed default)
- Verdict: **change required** — id `<verb-led-change-id>`
- Capabilities the delta touches: `<capability>` (ADDED / MODIFIED / REMOVED)

<!-- or, when the work genuinely registers no requirement change: -->

- Verdict: `Spec-rite: none — <the reason, one line>`

<!-- workspace mode: one verdict per affected repo that runs the workflow, each with the policy
     read for that repo (backlog-config.md, Precedence); an affected repo without one gets none -->

- `org/repo-a` — schema `<name>`; policy `required` (from `repo-a/.github/backlog.yml`); verdict
  **change required** — id `<verb-led-change-id>`, created and validated in `repo-a`; capabilities
  `<capability>` (MODIFIED)
- `org/repo-b` — schema `<name>`; policy `triage` (from the workspace `backlog.yml`); verdict
  `Spec-rite: none — <the reason, one line>`

The verdict is a decision recorded here, not one made at implementation time. `execute-backlog`
re-checks it against the real change surface, raises it on its own when the work outgrew the item,
and stops for the user before ever lowering it. Protocol: the file
`skills/execute-backlog/references/spec-rite.md` in the `execute-backlog` skill.

### Execution profile   <!-- only when the item produces code -->

| Slice | Tier | Reason |
|---|---|---|
| cancel endpoint | `strong` | public contract |
| cancellation rules and tests | `standard` | contract written in FR1 and FR2 |
| API reference page | `light` | derived from the endpoint |

Tier by the criterion of `agent-delegation`. Never a model name: the config maps tiers to models.

### Affected files/components

- `path/…` — why it changes.

</details>
```

Omit the *Spec rite* section entirely when no target repository runs such a workflow — an empty
heading is worse than no heading, and the gate is a no-op there. In workspace mode the section lists
only the affected repositories that run one.

## Section names

One name per section and per language, used exactly as written:

| English | Português (pt-BR) |
|---|---|
| Summary | Resumo |
| Problem | Problema |
| Goal | Objetivo |
| Scope | Escopo |
| Out of scope | Fora de escopo |
| Acceptance criteria | Critérios de aceite |
| Context | Contexto |
| Functional requirements | Requisitos funcionais |
| Dependencies | Dependências |
| Risks | Riscos |
| Test strategy | Estratégia de teste |
| Affected repositories | Repositórios afetados |
| Technical details | Detalhes técnicos |
| Glossary | Glossário |
| Technical requirements | Requisitos técnicos |
| Spec rite | Spec rite |
| Execution profile | Perfil de execução |
| Affected files/components | Arquivos afetados |

Another language: translate each name once and keep that name through the whole item, and through
every issue of a split.

## Parent item

The body of the issue that groups a split. Short, because the parts carry the work: GitHub lists the
sub-issues and their progress, so no task list repeats them. Spec rite, Execution profile and Glossary
live in the parts.

```markdown
## Summary

Up to three lines, same rule as above.

## Goal

What exists once every part is done.

## Scope

- What the set covers.

## Out of scope

- What no part of the set does.

## Acceptance criteria

- [ ] How we know the set is done — what only holds with all the parts together, never "part 1 is done".
```

## Field guidance

Each value is shown in the preview with a 1-line rationale:

- **Type**: from what the work is — a defect, a new capability, or any other task — and only among
  the names the organization returned. None fits → leave it empty, and the preview shows the names there are.
  A parent gets one too.
- **Status**: config default (usually Backlog).
- **Priority**: infer from user wording and blast radius; when in doubt propose the middle option.
- **Size/Estimate**: from the number of affected files/repos and requirement count; never present
  as certainty — it is a triage hint, not a commitment. An L or XL that stays one item says why
  in the preview (`split-decision.md`). A parent gets neither: its parts carry them, and the sum would
  count twice.
- **Labels**: only labels that already exist in the repo (`gh label list`); map via config
  `labels:` when present.
- **Assignees**: empty, unless the config's `assignees` or the person names a login; the reason shown is
  that `execute-backlog` assigns whoever runs the item when it moves to In progress.
