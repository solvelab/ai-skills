# Change: Trazer um quadro para o padrão

## Why

O `check-board.py` (#344) diz o que está fora do padrão, e parar aí deixa o trabalho todo com a pessoa: quatro views, filtros, campos
visíveis, descrição e README, quadro por quadro. No quadro AI-SKILLS isso foi feito uma vez, com comandos escritos na hora; o próximo
começaria do zero, e a organização tem nove quadros a corrigir (#346). Issue: #345, segunda parte da #343.

## What Changes

- `backlog`: o `check-board.py` ganha `--apply`. Sem aprovação, ele só mostra a lista de mudanças e um código. Com
  `--approve <código>`, ele salva uma cópia do quadro, aplica a lista, lê de volta cada escrita e compara os cards.
- `backlog`: o `board-standard.json` passa a dizer também como são as views originais do GitHub, as opções com que o campo Priority
  nasce e onde clicar no que só a tela faz. A descrição e o README propostos ficam em `references/board-readme.md`.
- `backlog`: quando há duas views com o mesmo nome, a conferência julga a mais próxima do padrão.
- `backlog`: a skill oferece a correção quando o quadro está fora do padrão e nunca a executa sozinha.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito "The backlog board standard is data and can be checked" alterado, e requisito novo "A board can be brought
  to the standard".

## Impact

- Skill afetada: `backlog`. Nenhuma entra, sai ou muda de nome.
- CI: o passo do autoteste já existe e cobre a opção nova.
- Nenhum quadro em uso é alterado nesta mudança. A migração dos quadros da organização é a #346.
