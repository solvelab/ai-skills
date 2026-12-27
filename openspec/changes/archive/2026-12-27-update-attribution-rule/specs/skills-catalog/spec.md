## ADDED Requirements

### Requirement: Nothing published carries an AI signature

The `conventional-commit` skill SHALL forbid any AI attribution in everything published in the person's name: commits, tags,
pull requests, issues, comments, reviews and releases, in public and private repositories. For a project whose rules require
the use of AI to be declared, it SHALL tell the reader to stop and ask the person before publishing.

The catalog SHALL ship a hook that fires before a shell command and denies the one that publishes a text carrying such a
signature. It SHALL look in the command, in the file the text is read from and in the shell scripts the command runs. The
denial SHALL quote the line, say where it was found and name the waiver, `ATTRIBUTION_RITE_MODE=inform`, for the session
through the environment or for one command as its prefix. A text that only mentions the tool SHALL pass. A text file that
cannot be read SHALL let the command run with a message. The hook SHALL make no network call, SHALL persist nothing, SHALL
declare what it does not cover, and SHALL carry a self-test run by the repository's CI as a blocking step.

The setup guide SHALL show the settings that stop the tool from asking for the signature, and how a second profile of the
same machine gets the rule.

#### Scenario: A signature in the text is denied

- **WHEN** `git commit`, `git tag`, `gh pr`, `gh issue`, `gh release` or `gh api` would publish a text with an AI signature,
  inline, in a heredoc or in the file it is read from
- **THEN** the command is denied, and the reason carries the line, its source and the waiver

#### Scenario: A signature inside a script is denied

- **WHEN** a command runs a shell script that publishes a text with an AI signature
- **THEN** the command is denied, and the reason names the script or the file

#### Scenario: Talking about the tool is allowed

- **WHEN** the text mentions Claude or AI as a subject, or quotes a signature in backticks
- **THEN** the hook exits without output

#### Scenario: A project requires the declaration

- **WHEN** the rules of the target project require the use of AI to be declared
- **THEN** the session stops and asks the person, and the line goes out only after their yes, with the waiver
