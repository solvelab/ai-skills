## MODIFIED Requirements

### Requirement: Code blocks compile or are marked

A fenced code block tagged with a compiled or type-checked language SHALL either be a module that compiles against the
skill's stated stack, or carry an explicit marker identifying it as an illustrative excerpt. A block SHALL be tagged
with the language it actually contains. A block MAY leave out an import or a name defined in a neighbouring block only
when the omission is listed in the table its compile check reads; a name that is neither declared nor listed is a
defect.

#### Scenario: Excerpt is distinguishable from broken code

- **WHEN** a skill shows a fragment that is not a complete module (a bare JSX element, a partial
  function body)
- **THEN** the block carries an excerpt marker, so a reader and a compile check can both tell it apart
  from a block that is simply wrong

#### Scenario: Compilable block is verified by compiling it

- **WHEN** a skill ships a block presented as usable code in a compiled language
- **THEN** it is extracted and compiled against the declared dependency versions before publication,
  and unresolved imports or type errors are fixed rather than shipped

#### Scenario: A TSX block that uses an absent API fails the pipeline

- **WHEN** a `tsx` block without the excerpt marker uses an export, property or prop the pinned version does not have
- **THEN** the pipeline fails and names the Markdown file and the line

#### Scenario: A concession nobody needs fails the pipeline

- **WHEN** the table lists an import, a neighbouring name, an element or an expected error that no block needs any more
- **THEN** the pipeline fails and names the entry to remove

#### Scenario: The declared version is the compiled version

- **WHEN** a skill with `tsx` blocks states a package version other than the one the check compiles against
- **THEN** the pipeline fails and names both versions

#### Scenario: A check that could not run is not a pass

- **WHEN** the dependencies are missing or the compiler output cannot be interpreted
- **THEN** the check exits non-zero and says that the blocks were not checked
