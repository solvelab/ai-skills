# Change: Install native Codex skills and portable rules

## Why

Issue #484 records that a pointer to generated wrappers leaves native discovery and personal rules unconfigured.

## What Changes

- Link source skills, expand personal rules and refresh them in the catalog clone.
- Back up replacements and offer global commit checks with local hook chaining.

## Impact

The skills-catalog installation contract, install.sh, smoke tests and setup guide change. All source skills are linked. No skill or discovery name changes.
