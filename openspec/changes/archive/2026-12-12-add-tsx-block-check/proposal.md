# Change: Checar no CI o tipo dos blocos TSX das skills

## Why

O requisito "Code blocks compile or are marked" vale para todo bloco, e o CI só confere a sintaxe de outras linguagens.
Sem medida, 118 dos 211 blocos `tsx` deixaram de passar no typecheck, e 48 falhavam mesmo com os imports completados
(issues #278 e #279). A correção foi feita à mão e volta a quebrar na próxima edição ou troca de versão.

## What Changes

- `scripts/check-tsx-blocks.py` extrai os blocos `tsx`, completa o que eles omitem a partir de uma tabela explícita e roda
  o TypeScript contra versões travadas. O erro sai com o arquivo e a linha do Markdown.
- `scripts/tsx-check/` guarda as dependências travadas e a tabela. Uma entrada que nada usa mais reprova.
- A versão que a skill declara precisa ser a versão contra a qual o bloco é compilado.
- O CI roda o script e o selftest dele.
- O requisito passa a aceitar bloco que omite imports, desde que a omissão esteja na tabela.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-authoring`: "Code blocks compile or are marked" passa a dizer como a omissão é declarada e conferida.

## Impact

- Skills afetadas: nenhuma. Composição do catálogo inalterada.
- O job de validação baixa pacotes npm, com lockfile e cache. Nenhum script de instalação de pacote é executado.
- Subir uma versão citada numa skill passa a exigir a subida em `scripts/tsx-check/package.json`.
