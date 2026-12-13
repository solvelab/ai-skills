# Change: Conferir se um quadro segue o padrão

## Why

A skill `backlog` preenche o card, mas nada descreve o quadro onde ele fica. O padrão só existe como configuração do quadro AI-SKILLS.
Dos outros nove quadros abertos da organização, oito têm as views originais do GitHub, e um está sem o campo Priority e com cinco das
seis automações desligadas: ali, um PR mesclado não move o card, e ninguém é avisado. Issue: #344, primeira parte da #343.

## What Changes

- `backlog`: arquivo novo `references/board-standard.json`, o padrão escrito como dado.
- `backlog`: script novo `references/check-board.py`, só de leitura, que compara um quadro com esse arquivo e diz o que falta e o que isso causa.
- `backlog`: a verificação inicial roda o script, e a prévia ganha uma linha quando o quadro está fora do padrão. Nunca bloqueia.
- `backlog`: chave `board_standard` na configuração, para desligar o aviso.

## Capabilities

### New Capabilities

Nenhuma.

### Modified Capabilities

- `skills-catalog`: requisito novo "The backlog board standard is data and can be checked", e "Backlog item creation skill" alterado.

## Impact

- Skill afetada: `backlog`. Nenhuma entra, sai ou muda de nome. `execute-backlog` não muda: o script novo importa o `move-card.py` dela.
- CI: um passo a mais, o autoteste do script.
- Nenhum quadro é alterado. Corrigir um quadro é a #345; migrar os da organização é a #346.
