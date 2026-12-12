# Change: Fazer mudança incompatível gerar versão major

## Why

A skill `conventional-commit` afirma que qualquer tipo com `!` ou rodapé `BREAKING CHANGE:` gera major, e o requisito
"Plugin groups are project domains, not skill subjects" conta com isso para avisar quem consome o catálogo. Neste
repositório a afirmação é falsa (issue #274). Duas causas em `.releaserc.json`:

- As `releaseRules` próprias vencem a regra padrão de major quando o tipo casa: `refactor` incompatível gera patch, e
  `chore` incompatível não gera nada.
- O `headerPattern` aceita o emoji do gitmoji, mas o `breakingHeaderPattern` do preset não. Com emoji, o `!` some.

A v3.5.0 saiu de um commit com `BREAKING CHANGE:` declarado e foi publicada como minor.

## What Changes

- `.releaserc.json`: regra `breaking → major` no topo das `releaseRules`, e `breakingHeaderPattern` tolerante a emoji no
  analisador e no gerador de notas.
- `conventional-commit`: o texto diz que a promessa depende dessas duas configurações.
- `.github/workflows/ci.yml`: o comentário do pin do preset passa a dizer o que foi medido.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "A declared breaking change always cuts a major".

## Impact

- Skills afetadas: `conventional-commit` (1.3.2 → 1.3.3). Composição do catálogo inalterada.
- A próxima mudança declarada incompatível publica uma major. Versões já publicadas não mudam.
