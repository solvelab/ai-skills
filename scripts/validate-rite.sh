#!/usr/bin/env bash
# Hard gate for the skills-rite OpenSpec schema.
#
# `openspec validate --strict` (v1.6.0) checks delta-spec format but NOT custom
# template sections, so the schema's mandatory groups would be advisory only.
# This script makes them structural: every active change must carry the gates
# before it can merge or archive.
#
# KNOWN LIMIT: this checks that the gate SECTIONS are present and correctly
# positioned, and — through validate-spec-rite.py — that a change EXISTS at all.
# It cannot check that either was earned: a ticked box with no probe behind it
# looks identical to one with, and a change scaffolded to satisfy the gate passes
# it. Existence is not honesty. The gate makes both a required, reviewable
# artifact; the review is what judges them.
#
# Usage: scripts/validate-rite.sh              (from repo root; CI runs it on every PR)
#        scripts/validate-rite.sh --selftest   (judge the version guard, then inject one
#                                               defect per rule the spec-rite check owns)
set -uo pipefail

CHANGES_DIR="openspec/changes"
fail=0

# The CLI is pinned on purpose, the same rule as the claude-code pin in ci.yml: a blocking gate on
# @latest fails this repository's builds on someone else's release schedule (1.12.0 was already
# published when this pin was written, 2026-09-04). Bump it deliberately: run
# `npx -y @fission-ai/openspec@<new> validate --all --strict` locally, then change the version here
# and the `(v1.6.0)` note in the header together.
OPENSPEC_PIN="1.6.0"

# A local `openspec` on PATH is used as-is within the 1.x series, so a contributor's binary can
# differ from CI's — that is why CI is the version of record. Another major is refused: measured with
# 2.4.0 on 2026-12-12 (issue #275), `validate --all --strict` fails all 4 items 1.6.0 passes, and
# `openspec update` or `init` replaces this catalog's skills/openspec/ with a link to its own skill.
# Within 1.x, 1.6.0 to 1.10.0 pass this tree; 1.11.0 on fails it by rules 1.6.0 does not have, so a
# failure under another 1.x says which version to repeat it with.
# Not covered: someone running those two commands by hand, before or without this gate.
openspec_supported() { [[ "$1" =~ ^1\.[0-9]+\.[0-9]+ ]]; }

if [ "${1:-}" = "--selftest" ]; then
  for v in 1.6.0 1.14.1; do
    openspec_supported "$v" || { echo "selftest: version guard refused '$v'"; exit 1; }
  done
  for v in 2.4.0 10.0.0 0.9.0 ""; do
    ! openspec_supported "$v" || { echo "selftest: version guard accepted '$v'"; exit 1; }
  done
  echo "version guard: 2/2 supported versions accepted, 4/4 others refused"
  exec python3 scripts/validate-spec-rite.py --selftest
fi

for dir in "$CHANGES_DIR"/*/; do
  [ -d "$dir" ] || continue
  name="$(basename "$dir")"
  [ "$name" = "archive" ] && continue

  tasks="$dir/tasks.md"
  if [ -f "$tasks" ]; then
    # Evidence & Sources lives in tasks.md, not design.md, on purpose: design.md is optional
    # (guarded by `[ -f ]` below), so a change without one would silently escape an evidence
    # gate placed there. tasks.md always exists — the schema tracks it for the apply phase.
    grep -q 'Evidence & Sources (MANDATORY)' "$tasks" || {
      echo "::error file=$tasks::Missing mandatory group 'Evidence & Sources (MANDATORY)'"; fail=1; }
    first_group="$(grep '^## ' "$tasks" | head -1)"
    case "$first_group" in
      *"Evidence & Sources (MANDATORY)"*) ;;
      *) echo "::error file=$tasks::'Evidence & Sources (MANDATORY)' must be the FIRST task group (found first: ${first_group:-none})"; fail=1 ;;
    esac
    # Simulation & Field Proof asks the question the other groups cannot: was the artifact ever RUN?
    # Position is not pinned here — first and last are the only structural anchors — but the schema
    # places it before Quality Gates, so the review has the simulation's findings in hand.
    grep -q 'Simulation & Field Proof (MANDATORY)' "$tasks" || {
      echo "::error file=$tasks::Missing mandatory group 'Simulation & Field Proof (MANDATORY)'"; fail=1; }
    grep -q 'Quality Gates (MANDATORY)' "$tasks" || {
      echo "::error file=$tasks::Missing mandatory group 'Quality Gates (MANDATORY)'"; fail=1; }
    grep -q 'Validation & Closure (MANDATORY)' "$tasks" || {
      echo "::error file=$tasks::Missing mandatory group 'Validation & Closure (MANDATORY)'"; fail=1; }
    last_group="$(grep '^## ' "$tasks" | tail -1)"
    case "$last_group" in
      *"Validation & Closure (MANDATORY)"*) ;;
      *) echo "::error file=$tasks::'Validation & Closure (MANDATORY)' must be the LAST task group (found last: ${last_group:-none})"; fail=1 ;;
    esac
  fi

  design="$dir/design.md"
  if [ -f "$design" ]; then
    grep -q 'Canonical Home & Cross-Links (MANDATORY)' "$design" || {
      echo "::error file=$design::Missing mandatory section 'Canonical Home & Cross-Links (MANDATORY)'"; fail=1; }
  fi
done

# Evidence shape of the mandatory groups + the density report. Separate file because it is a
# different KIND of check: this script asks whether the gate sections exist, that one asks whether
# a ticked box says what it ran. Its own header declares what it cannot do.
python3 scripts/validate-rite-evidence.py || fail=1

# Whether a change exists at all. Separate again, and for the reason the loop above makes obvious:
# every check up to here iterates over active changes, so a pull request that opened none passes
# them all vacuously. This one reads the diff instead of the changes directory.
python3 scripts/validate-spec-rite.py || fail=1

if command -v openspec >/dev/null 2>&1; then
  found="$(openspec --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1)"
  if openspec_supported "$found"; then
    openspec validate --all --strict || {
      fail=1
      [ "$found" = "$OPENSPEC_PIN" ] || echo "  openspec $found is on PATH and CI runs $OPENSPEC_PIN; later versions have more --strict rules. Repeat with: npx -y @fission-ai/openspec@$OPENSPEC_PIN validate --all --strict"
    }
  else
    echo "::error::openspec ${found:-of unreadable version} on PATH is not supported here: this gate was measured with $OPENSPEC_PIN (1.x)."
    echo "  Install it:             npm install -g @fission-ai/openspec@$OPENSPEC_PIN"
    echo "  Or validate without it: npx -y @fission-ai/openspec@$OPENSPEC_PIN validate --all --strict"
    echo "  Do not run 'openspec init' or 'openspec update' of 2.x here: they replace skills/openspec/."
    fail=1
  fi
else
  npx -y "@fission-ai/openspec@$OPENSPEC_PIN" validate --all --strict || fail=1
fi

if [ "$fail" -ne 0 ]; then
  echo "rite gate FAILED"
  exit 1
fi
echo "rite gate OK"
