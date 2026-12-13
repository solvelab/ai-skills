# Change: O item do backlog nasce com o card inteiro, e um item bloqueado avisa antes do plano

## Why

Em 2026-12-13, as 122 issues deste repositório tinham Status, e nenhuma criada pela skill tinha tipo, dependência ligada ou item pai
(issue #327). A dependência ficava só no texto: as issues 315, 279 e 198 dependiam de outra e o quadro não mostrava. A mesma seção
aparecia com nomes diferentes, e o corpo não tinha resumo.

## What Changes

- `backlog`: tipo, dependências e item pai ligados no GitHub, card inteiro na prévia e conferido depois de criar.
- `backlog`: o template abre com um resumo, põe a parte técnica em blocos recolhidos e dá um nome só a cada seção, por idioma.
- `execute-backlog`: com bloqueio aberto, para e pergunta antes do plano.
- `move-card.py`: lista os bloqueios abertos ao mover para Ready ou In progress. Avisa e não recusa.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: "Backlog item creation skill" e "Backlog execution skill".

## Impact

- Skills afetadas: `backlog` e `execute-backlog`; em `code-locale`, só o nome da seção Glossary no exemplo. Nenhuma entra, sai ou
  muda de nome.
- Conta sem tipos de issue, ou `gh` anterior à 2.94.0: a criação avisa e segue só com a label.
- Os códigos de saída do `move-card.py` não mudam, e o hook `board-rite.py` não é tocado.
- Issues já criadas não são alteradas.
