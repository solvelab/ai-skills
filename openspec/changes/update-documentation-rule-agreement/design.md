## Context

Findings D1-D11 and M4 of `research/opus-5-6-audit`, checked against `origin/master` at `7b9966f`.

## Goals / Non-Goals

**Goals:** every rule of `documentation` can be met by one page; the other five statements are true.

**Non-Goals:** `claude-statusline` prices (#409); rewriting this repository's documentation; any new checker rule.

## Decisions

- README exemption (maintainer decision).
  It departs from the Standard README specification, which R1 cites; the reference says so.
- Owner rule removed with no replacement (maintainer decision). "Owner" of a kind of fact is a different rule and stays.
- R4 field names: `Type · Default · Range · Reload` beside `Tipo · Padrão · Faixa · Recarrega`. A facts line uses
  one set; a line with bold names of both sets is a finding. That is new for a line that passed on its Portuguese
  names while carrying a bold English one. Every entry that failed before for order or a missing line still fails,
  except English-only names, which are now accepted.
- The exemption covers `README.md` and mirrors named by a two-letter language (`README.pt-BR.md`), not
  `README.api.md`. R8 keeps its own, wider pattern.
- Height check: same posture within 2% of each other; a seated or crouched group at or above 98% of the standing
  median fails. 98% is the tolerance the check already carries. Passing does not prove the scale right.

## Canonical Home & Cross-Links (MANDATORY)

| Rule / doctrine touched | Canonical skill | Action (link / move / already canonical) |
|---|---|---|
| page index, fact ownership, option anatomy | documentation | already canonical |
| scale between pose groups | sprite-animation | already canonical |
| concurrency minimum | bug-hunter | already canonical |

## Risks / Trade-offs

- A long README loses the index finding: R8 still bounds it at 200 lines.
- `**Type**` or `**Default**` in a first body line now counts as a facts line, as `**Padrão**` does today.
