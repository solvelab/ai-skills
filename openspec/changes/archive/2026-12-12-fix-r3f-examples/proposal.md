# Change: Corrigir os exemplos quebrados das skills de R3F

## Why

As dez skills `r3f-*` afirmam que todo bloco `tsx` é um módulo completo que passa no typecheck. A medição diz outra
coisa (issue #278): 118 dos 211 blocos falham como estão, e 48 continuam falhando depois de receber os imports que
omitem. Parte deles quebra ao executar:

- `useGameStore(selector, shallow)` entra em laço no zustand 5.
- `<div>` e `<button>` soltos dentro do `Canvas` lançam erro.
- `useGLTF(null)` lança erro; `Merged` com geometrias soltas derruba a cena.
- `output_fragment`, `setGravity` e `iridescenceThicknessRange` não existem mais nas versões atuais.

## What Changes

- Os exemplos quebrados são corrigidos e montam no Chrome.
- A afirmação de typecheck passa a dizer o que foi completado antes de verificar, e qual exceção ficou.
- As versões verificadas sobem para `three` 0.187, `@react-three/fiber` 9.8 e `react` 19.3.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: entra o requisito "R3F examples run on the versions they declare".

## Impact

- Skills afetadas: as dez `r3f-*`, todas com bump de patch. Composição do catálogo inalterada.
- `iridescenceThicknessMinimum` e `iridescenceThicknessMaximum` só existem a partir do `three` r187. O exemplo traz a
  forma antiga no comentário.
