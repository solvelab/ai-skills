## MODIFIED Requirements

### Requirement: The catalog carries no credentials

The repository SHALL be scanned for credentials by a script wired into CI. The gate SHALL run against
the **working tree**, which can be kept clean; a separate on-demand mode SHALL report findings in the
full git history without gating, because a secret already published cannot be removed by a later
commit and a gate that can never pass is one contributors learn to ignore.

Both modes SHALL read every text file git lists, whatever its name or suffix, dotfiles included; the
working-tree mode also reads untracked files that are not ignored. A binary file is skipped and SHALL be
counted in the output. A file that cannot be read, or a directory that is not a repository, SHALL make
the scan exit with an error instead of passing.

A finding SHALL name the file, the line and the class, and SHALL NOT print the matched value or any part
of it, because the output goes to the CI log.

Findings that are operational detail rather than credentials — IPv4 addresses, public or private,
internal hostnames — SHALL be reported distinctly and SHALL NOT fail the build.

A credential SHALL be reported whether it comes after a real line break or tab or after an escaped one: `\n`,
`\t` and `\r` written as two characters, and the hexadecimal forms of the same three characters (`\x0a`,
`\u000a`). One definition SHALL say which escapes count, for every class. What the text shows without that
definition SHALL still be reported, and a credential SHALL NOT be read through an escaped break.
Escapes left out, and an assigned secret whose quotes are escaped, SHALL be named in the script's known
limits.

The scanner SHALL carry a self-test, wired into CI beside the scan, that injects one credential per
pattern it claims to detect and asserts each class is reported, including a credential preceded by a
word the placeholder filter recognises and one wrapped in angle brackets, because the filter that
silences documentation placeholders SHALL apply to the matched token only and never to the text
around it. The self-test SHALL build its samples at run time rather than carry them as literals, so
the scanner's own source does not fail the scan. The pattern set SHALL cover fine-grained GitHub
tokens (`github_pat_`) and `sk-`-prefixed API keys in addition to the classic classes.

#### Scenario: A credential added to the tree fails the build

- **WHEN** a change introduces an API key, token, private key, JWT or a connection string carrying a
  password into any tracked text file
- **THEN** the CI secret scan fails and names the file and the matched class

#### Scenario: A credential in a file without a known suffix fails the build

- **WHEN** a token is written to a `.rs` file, a `.html` file, a file without a suffix, or a `.env` at the
  root or in a subdirectory
- **THEN** the scan fails and names the file and the line

#### Scenario: The finding does not leak the secret

- **WHEN** the scan reports a credential
- **THEN** its output carries the file, the line and the class, and the matched value appears nowhere in it

#### Scenario: A four-part version does not fail the build

- **WHEN** a tracked file names a version such as `1.0.85.0`
- **THEN** it is at most reported as operational detail and the scan passes

#### Scenario: A scan that could not read is not a pass

- **WHEN** a listed file cannot be read or the directory is not a git repository
- **THEN** the scan exits non-zero and says what was not read

#### Scenario: An example credential is written so it cannot be mistaken for one

- **WHEN** documentation needs to show a connection string or a secret-shaped value
- **THEN** it uses an unmistakable placeholder, so the scanner does not have to guess and a reader
  cannot copy something that looks real

#### Scenario: History is reported, not gated

- **WHEN** the history contains a finding that a later commit already removed from the tree
- **THEN** the audit mode reports it with its class, and the build is not failed by it

#### Scenario: A credential after a placeholder word is still a credential

- **WHEN** a real-shaped token is written after the word `test` (`test_token = ghp_…`) or between
  angle brackets (`<ghp_…>`)
- **THEN** the scanner reports it, because the placeholder filter is applied to the token and not to
  the forty characters before it

#### Scenario: A scanner pattern that cannot fire is caught

- **WHEN** a change to the scanner silently stops one of its patterns from matching its sample
- **THEN** `--selftest` fails naming the pattern, because a clean tree and a pattern that cannot fire
  are otherwise indistinguishable

#### Scenario: A credential right after an escaped line break

- **WHEN** a one-line `.env` or a JSON string carries a credential right after `\n`, `\t` or `\r` written as two
  characters
- **THEN** the scan fails and names the file, the line and the class, and its output does not contain the value

#### Scenario: A placeholder before an escaped line break

- **WHEN** a connection string with a placeholder word is followed, after an escaped line break, by one with a
  real password
- **THEN** the second one is reported

#### Scenario: A longer word with the shape of a key inside

- **WHEN** the shape of a key that needs a word boundary comes right after a letter, a digit or an underscore that is not part of an escape
- **THEN** the scanner reports nothing for it
